(function () {
    var sheet = document.getElementById('mobile-more-sheet');
    var opener = document.querySelector('[data-mobile-more-open]');
    if (!sheet || !opener) return;
    var closers = sheet.querySelectorAll('[data-mobile-more-close]');

    function openSheet() {
        sheet.hidden = false;
        opener.setAttribute('aria-expanded', 'true');
        document.body.classList.add('mobile-more-open');
        var close = sheet.querySelector('.mobile-more-close');
        if (close) close.focus({ preventScroll: true });
    }

    function closeSheet() {
        sheet.hidden = true;
        opener.setAttribute('aria-expanded', 'false');
        document.body.classList.remove('mobile-more-open');
        opener.focus({ preventScroll: true });
    }

    opener.addEventListener('click', openSheet);
    closers.forEach(function (button) {
        button.addEventListener('click', closeSheet);
    });
    document.addEventListener('keydown', function (event) {
        if (event.key === 'Escape' && !sheet.hidden) closeSheet();
    });
})();
