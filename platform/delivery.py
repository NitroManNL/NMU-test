"""Uitgaande berichten. Geen netwerkverkeer bij het claimen of afronden."""
import logging
import os
import smtplib
import ssl
from email.message import EmailMessage
from urllib.parse import urlparse

import core


# De applicatie verstuurt alleen naar actieve accounts, zonder bijlagen.
PENDING = """FROM notifications n JOIN users u ON n.person=u.id
    JOIN companies c ON c.id=u.company
    LEFT JOIN delivery_attempts d ON d.notice=n.id
    WHERE n.sent IS NULL AND u.active=1 AND c.active=1"""
DELAYS = (60, 300, 900)


def message(s, row, origin):
    path = row['target']
    body = row['body']
    if path.startswith('@'):
        token = core.mail_token(s, row)
        if not token:
            return None
        path = path[1:]+'/'+token
        body = 'Deze link vervalt 30 minuten na de aanvraag.'
    return body+'\n'+origin+'/app#'+path


def preview(s, origin):
    for row in s.many('SELECT n.*,u.email '+PENDING+' ORDER BY n.created'):
        text = message(s,row,origin)
        if text is not None:
            print(row['email'], row['subject'], text)


def metrics(s):
    rows = s.many('SELECT d.state,d.started '+PENDING)
    current = core.now()
    return dict(sending=sum(r['state']=='sending' and r['started']>current-600 for r in rows),
                waiting=sum(not r['state'] for r in rows),
                scheduled=sum(r['state']=='retry' for r in rows),
                failed=sum(r['state']=='failed' for r in rows),
                uncertain=sum(r['state']=='uncertain' or
                              (r['state']=='sending' and r['started']<=current-600) for r in rows))


def claim(origin):
    with core.db() as s:
        stamp = core.now()
        row = s.one('SELECT n.*,u.email,d.attempts '+PENDING+"""
             AND (d.notice IS NULL OR (d.state='retry' AND d.retry_at<=?))
             ORDER BY CASE WHEN n.target LIKE '@%' THEN 0 ELSE 1 END,n.created,n.id LIMIT 1""",stamp)
        if not row:
            return None
        text = message(s,row,origin)
        if text is None:
            s.sql("UPDATE notifications SET sent=?,body='Vervallen' WHERE id=?",stamp,row['id'])
            return {}
        s.sql("""INSERT INTO delivery_attempts VALUES(?,1,'sending',?,NULL)
                 ON CONFLICT(notice) DO UPDATE SET attempts=delivery_attempts.attempts+1,
                 started=excluded.started,state='sending',retry_at=NULL""",row['id'],stamp)
        return dict(id=row['id'], email=row['email'], subject=row['subject'], body=text,
                    attempt=(row['attempts'] or 0)+1)


def finish(job, state):
    with core.db() as s:
        stamp = core.now()
        retry = None
        if state=='retry':
            if job['attempt'] > len(DELAYS):
                state='failed'
            else:
                retry=stamp+DELAYS[job['attempt']-1]
        if state=='sent':
            s.sql("""UPDATE notifications SET sent=?,body=CASE WHEN target LIKE '@%' THEN 'Verzonden'
                     ELSE body END WHERE id=? AND sent IS NULL""",stamp,job['id'])
        s.sql("UPDATE delivery_attempts SET state=?,retry_at=? WHERE notice=? AND state='sending' AND attempts=?",
              state,retry,job['id'],job['attempt'])


def smtp(job):
    # Bij een onderbroken overdracht is onbekend of de mailserver het bericht aannam.
    transmitting = False
    client = None
    try:
        msg = EmailMessage()
        msg['Subject']='NMU · '+job['subject']
        msg['From']=os.environ['SMTP_FROM']
        msg['To']=job['email']
        msg['Message-ID']='<nmu.'+job['id']+'@'+os.environ['SMTP_FROM'].rsplit('@',1)[-1]+'>'
        msg.set_content(job['body'])
        client=smtplib.SMTP_SSL(os.environ['SMTP_HOST'],465,context=ssl.create_default_context(),timeout=10)
        client.login(os.environ['SMTP_USER'],os.environ['SMTP_PASSWORD'])
        transmitting=True
        client.send_message(msg,to_addrs=[job['email']])
        return 'sent'
    except smtplib.SMTPRecipientsRefused as exc:
        return 'retry' if all(400<=v[0]<500 for v in exc.recipients.values()) else 'failed'
    except smtplib.SMTPResponseException as exc:
        return 'retry' if 400<=exc.smtp_code<500 else 'failed'
    except (OSError,smtplib.SMTPException):
        return 'uncertain' if transmitting else 'retry'
    except (ValueError,TypeError):
        return 'failed'
    finally:
        if client:
            try:client.close()
            except OSError:pass


def configured(origin):
    parsed=urlparse(origin)
    return bool(parsed.scheme=='https' and parsed.hostname and not parsed.username and
                not (parsed.path or parsed.query or parsed.fragment) and
                all(os.environ.get(k) for k in ('SMTP_HOST','SMTP_FROM','SMTP_USER','SMTP_PASSWORD')))


def process(origin, limit=20):
    if not configured(origin):
        raise ValueError('Controleer de HTTPS-origin en alle SMTP-instellingen.')
    count=0
    for _ in range(limit):
        job=claim(origin)
        if job is None:break
        if not job:continue
        outcome=smtp(job)
        finish(job,outcome)
        if outcome=='sent':count+=1
        else:logging.warning('NMU-mailstatus %s', outcome)
    return count
