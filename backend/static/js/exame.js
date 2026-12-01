

    // 2. Lógica do Acordeão
    document.querySelectorAll('.accordion-header').forEach(header => {
        header.addEventListener('click', () => {
            const accordion = header.parentElement;
            accordion.classList.toggle('active');
        });
    });

    // 3. Monitoramento de Checkboxes e Geração de Texto
    const checkboxes = document.querySelectorAll('.sin-check');
    const scriptBox = document.getElementById('confession-script');
    const lastTimeSelect = document.getElementById('last-time');

    function updateScript() {
        const timeValue = lastTimeSelect.value;
        let sinsList = "";

        checkboxes.forEach(cb => {
            if (cb.checked) {
                sinsList += `• ${cb.getAttribute('data-statement')}\n`;
            }
        });

        const fullScript = `Abençoe-me, Padre, porque pequei.
Minha última confissão foi ${timeValue}.

${sinsList}
Estes são os pecados de que me lembro. Peço o perdão, a penitência e a absolvição de Deus.`;

        scriptBox.innerText = fullScript;
    }

    checkboxes.forEach(cb => {
        cb.addEventListener('change', updateScript);
    });

    // 4. Copiar para a Área de Transferência
    function copyToClipboard() {
        const text = scriptBox.innerText;
        navigator.clipboard.writeText(text).then(() => {
            const btn = document.querySelector('.btn-copy');
            const originalText = btn.innerHTML;
            btn.innerHTML = "✅ Copiado!";
            setTimeout(() => { btn.innerHTML = originalText; }, 2000);
        });
    }

    // 5. Limpar Tudo
    function clearAll() {
        if (confirm("Deseja limpar todas as marcações? Isso não pode ser desfeito.")) {
            checkboxes.forEach(cb => cb.checked = false);
            lastTimeSelect.selectedIndex = 0;
            updateScript();
            window.scrollTo({ top: 0, behavior: 'smooth' });
        }
    }

    // Inicializar o script
    updateScript();
