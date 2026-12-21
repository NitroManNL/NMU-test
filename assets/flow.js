// Pure pilot rules. No accounts, payments, network requests or real customer data.
(() => {
  function hasContact(value) {
    const s = String(value).normalize('NFKC');
    return /@|https?:\/\/|www\.|\b[a-z0-9-]+\.(?:nl|com|net|be|de|eu|org|io)\b|(?:^|[^\d])(?:\+31[ .()-]*(?:0[ .()-]*)?|0031[ .()-]*|0)(?:\d[ .()-]*){8}\d(?!\d)|\+\d(?:[ ().-]*\d){8,14}\b/i.test(s);
  }

  // Integer cents, after Flex discount, before VAT. Round only once per order.
  function exampleFee(amount,kind='first') {
    if (!Number.isSafeInteger(amount) || amount<0 || amount>1e12) throw new RangeError('amount');
    const basis = kind==='repeat' ? 100*amount : kind==='series' ? 50*amount :
      250*Math.min(500000,amount) +
      150*Math.min(2000000,Math.max(0,amount-500000)) +
      75*Math.max(0,amount-2500000);
    return Math.round(basis/10000);
  }
  window.NMUFlow=Object.freeze({hasContact,exampleFee});
})();
