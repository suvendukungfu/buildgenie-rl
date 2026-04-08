(function() {
    const rootId = 'buildgenie-root';
    const iframeId = 'buildgenie-iframe';

    function init() {
        const container = document.getElementById(rootId);
        if (!container) return;

        // Configuration via data-attributes for Senior-Level DX
        const baseUrl = container.getAttribute('data-base-url') || 'http://127.0.0.1:8013';
        const height = container.getAttribute('data-height') || '600px';

        // Create Iframe pointing to the simulation server
        const iframe = document.createElement('iframe');
        iframe.id = iframeId;
        iframe.src = baseUrl;
        iframe.style.width = '100%';
        iframe.style.height = height;
        iframe.style.border = 'none';
        iframe.style.borderRadius = '12px';
        iframe.style.boxShadow = '0 10px 30px rgba(0,0,0,0.5)';
        
        container.appendChild(iframe);
        console.log(`BuildGenie-RL Widget Initialized [Host: ${baseUrl}]`);
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
})();
