(() => {
  const de = document.documentElement;
  const vw = window.innerWidth;
  const wide = [];
  document.querySelectorAll('body *').forEach((el) => {
    const r = el.getBoundingClientRect();
    if (r.width > 0 && r.right > vw + 1) {
      wide.push({
        tag: el.tagName.toLowerCase(),
        cls: (el.className && el.className.toString().slice(0, 40)) || '',
        right: Math.round(r.right),
        width: Math.round(r.width),
      });
    }
  });
  return {
    vw,
    scrollWidth: de.scrollWidth,
    bodyWidth: document.body.getBoundingClientRect().width,
    offenders: wide.slice(0, 14),
  };
})()
