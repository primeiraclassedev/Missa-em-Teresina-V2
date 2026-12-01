document.addEventListener('DOMContentLoaded', function () {
    const openButtons = document.querySelectorAll('.confession-modal-trigger');
    let activeModal = null;

    function openModal(modal) {
        if (!modal) return;

        modal.hidden = false;
        document.body.classList.add('modal-open');
        activeModal = modal;

        const modalBox = modal.querySelector('.confession-modal__box');

        setTimeout(function () {
            modalBox.focus();
        }, 50);
    }

    function closeModal(modal) {
        if (!modal) return;

        modal.hidden = true;
        document.body.classList.remove('modal-open');
        activeModal = null;
    }

    openButtons.forEach(function (button) {
        button.addEventListener('click', function () {
            const modalId = button.getAttribute('data-modal-target');
            const modal = document.getElementById(modalId);

            openModal(modal);
        });
    });

    document.addEventListener('click', function (event) {
        if (event.target.hasAttribute('data-modal-close')) {
            const modal = event.target.closest('.confession-modal');

            closeModal(modal);
        }
    });

    document.addEventListener('keydown', function (event) {
        if (event.key === 'Escape' && activeModal) {
            closeModal(activeModal);
        }
    });
});