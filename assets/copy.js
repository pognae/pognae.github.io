/* 코드 블록 원클릭 복사 — 모든 글 페이지에서 /assets/copy.js로 불러온다.
   스크립트가 없거나 실패해도 본문·복사(드래그)에는 영향이 없다. */
(function () {
  function copyText(text) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      return navigator.clipboard.writeText(text);
    }
    return new Promise(function (resolve, reject) {
      var ta = document.createElement('textarea');
      ta.value = text;
      ta.setAttribute('readonly', '');
      ta.style.position = 'fixed';
      ta.style.top = '-1000px';
      document.body.appendChild(ta);
      ta.select();
      try {
        document.execCommand('copy') ? resolve() : reject(new Error('copy failed'));
      } catch (e) {
        reject(e);
      } finally {
        document.body.removeChild(ta);
      }
    });
  }

  function wrap(pre) {
    if (pre.parentNode && pre.parentNode.classList && pre.parentNode.classList.contains('code-wrap')) {
      return;
    }
    var box = document.createElement('div');
    box.className = 'code-wrap';
    pre.parentNode.insertBefore(box, pre);
    box.appendChild(pre);

    var btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'copy-btn';
    btn.textContent = '복사';
    btn.setAttribute('aria-label', '이 코드 복사');
    box.appendChild(btn);

    btn.addEventListener('click', function () {
      copyText(pre.innerText).then(
        function () {
          btn.textContent = '복사됨';
          btn.classList.add('done');
          window.setTimeout(function () {
            btn.textContent = '복사';
            btn.classList.remove('done');
          }, 1500);
        },
        function () {
          btn.textContent = '직접 선택';
          window.setTimeout(function () {
            btn.textContent = '복사';
          }, 1500);
        }
      );
    });
  }

  var blocks = document.querySelectorAll('.post-body pre');
  for (var i = 0; i < blocks.length; i++) wrap(blocks[i]);
})();
