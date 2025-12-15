const API_URL = "http://127.0.0.1:8000";

const app = {
    state: {
        step: 1,
        docType: '',
        selectedTemplate: null, // { name, path }
        formData: {},
        debounceTimer: null
    },

    // 1. DATA: Categories (Static)
    documentTypes: [
        { name: 'Pago con error', icon: 'fa-triangle-exclamation' },
        { name: 'Código no tributario', icon: 'fa-file-invoice-dollar' },
        { name: 'Esquela', icon: 'fa-envelope-open-text' },
        { name: 'Carta informativa', icon: 'fa-circle-info' },
        { name: 'Resolución de Multa', icon: 'fa-gavel' },
        { name: 'Orden de Pago', icon: 'fa-money-bill-wave' },
        { name: 'Carta Inductiva', icon: 'fa-magnifying-glass-chart' },
        { name: 'Solicitud de Devolución', icon: 'fa-file-invoice-dollar' }
    ],

    // 2. DATA: Templates (Fetched from Backend)
    templates: [],

    init: async function () {
        this.renderDocuments();
        await this.fetchTemplates();
    },

    // --- API CALLS ---

    fetchTemplates: async function () {
        const container = document.getElementById('case-list-container');
        container.innerHTML = '<div style="padding:20px;text-align:center;">Cargando plantillas...</div>';

        try {
            const res = await fetch(`${API_URL}/templates`);
            this.templates = await res.json();
            this.renderCases(this.templates);
        } catch (err) {
            console.error(err);
            container.innerHTML = '<div style="padding:20px;text-align:center;color:red;">Error conectando con el sistema. Asegúrate que backend/main.py esté corriendo.</div>';
        }
    },

    fetchSchema: async function (filename) {
        try {
            const res = await fetch(`${API_URL}/templates/${filename}/schema`);
            const data = await res.json();
            return data.fields; // [{key, label, type, options}, ...]
        } catch (err) {
            alert("Error leyendo la plantilla: " + err);
            return [];
        }
    },

    generatePreview: async function () {
        // HIGH FIDELITY PREVIEW (PDF via Backend)
        const payload = {
            filename: this.state.selectedTemplate.name,
            data: this.state.formData
        };

        const previewContainer = document.querySelector('.preview-canvas');
        const statusLabel = document.querySelector('.preview-status');

        // UX: Show "Updating..." state without removing current PDF
        if (statusLabel) {
            statusLabel.innerHTML = '<span class="status-dot" style="background:orange;"></span> Actualizando documento...';
        }

        try {
            // Call the PDF generation endpoint directly
            const res = await fetch(`${API_URL}/generate`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });

            if (!res.ok) throw new Error("Error generando PDF");

            const blob = await res.blob();
            const url = URL.createObjectURL(blob);

            // UX: Seamless replacement
            // Create new iframe hidden, wait for load, then swap? 
            // Simple approach: Just replace content.
            previewContainer.innerHTML = `
                <iframe src="${url}#toolbar=0&view=FitH" width="100%" height="100%" style="border:none; box-shadow: 0 4px 10px rgba(0,0,0,0.2);"></iframe>
            `;

            if (statusLabel) {
                statusLabel.innerHTML = '<span class="status-dot"></span> Documento listo y fiel al original';
            }

            // Visual Feedback
            const dot = document.querySelector('.status-dot');
            if (dot) {
                dot.style.background = '#00ff00';
                setTimeout(() => dot.style.background = 'var(--success-green)', 500);
            }

        } catch (err) {
            console.error(err);
            if (statusLabel) {
                statusLabel.innerHTML = '<span class="status-dot" style="background:red;"></span> Error al actualizar';
            }
        }
    },

    downloadPDF: async function () {
        // SLOW GENERATION (Final PDF)
        alert("Generando PDF oficial... por favor espere unos segundos.");

        const payload = {
            filename: this.state.selectedTemplate.name,
            data: this.state.formData
        };

        try {
            const res = await fetch(`${API_URL}/generate`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });

            if (!res.ok) throw new Error("Error generando PDF");

            const blob = await res.blob();
            const url = URL.createObjectURL(blob);
            window.open(url, '_blank');

        } catch (err) {
            alert("Error: " + err.message);
        }
    },

    // --- RENDERERS ---

    renderDocuments: function () {
        const container = document.getElementById('doc-grid-container');
        if (!container) return;
        container.innerHTML = '';
        this.documentTypes.forEach(doc => {
            const card = document.createElement('div');
            card.className = 'doc-card';
            card.onclick = () => this.selectDocument(doc.name);
            card.innerHTML = `
                <div class="doc-icon"><i class="fa-solid ${doc.icon}"></i></div>
                <div class="doc-name">${doc.name}</div>
            `;
            container.appendChild(card);
        });
    },

    renderCases: function (list) {
        const container = document.getElementById('case-list-container');
        container.innerHTML = '';

        if (list.length === 0) {
            container.innerHTML = '<div style="padding:20px;text-align:center;">No hay plantillas disponibles en D:/PLANTILLAS</div>';
            return;
        }

        list.forEach(tpl => {
            // Try to extract a code from filename if starts with numbers (e.g. "5211_Pago.docx")
            const match = tpl.name.match(/^(\d+)/);
            const code = match ? match[1] : null;
            const cleanName = tpl.name.replace('.docx', '').replace(/_/g, ' ');

            const div = document.createElement('div');
            div.className = 'case-item';
            div.innerHTML = `
                <div class="case-info">
                    <span class="case-desc">${cleanName}</span>
                </div>
                <i class="fa-solid fa-chevron-right" style="color:#ccc;"></i>
            `;
            div.onclick = () => this.selectTemplate(tpl);
            container.appendChild(div);
        });
    },

    renderForm: function (schema) {
        const container = document.querySelector('.form-content');
        container.innerHTML = ''; // Clear prev form

        // Reset Form Data
        this.state.formData = {};

        // Group fields? simplified: just list them
        schema.forEach(field => {
            if (field.type === 'readonly') return; // Skip read-only fields in form

            const div = document.createElement('div');
            div.className = 'form-group';

            const label = document.createElement('label');
            label.textContent = field.label;
            div.appendChild(label);

            let input;

            if (field.type === 'select') {
                input = document.createElement('select');
                input.innerHTML = '<option value="">-- Seleccionar --</option>';
                field.options.forEach(opt => {
                    input.innerHTML += `<option value="${opt}">${opt}</option>`;
                });
            } else if (field.type === 'date') {
                input = document.createElement('input');
                input.type = 'date';
            } else if (field.label.toLowerCase().includes('domicilio') || field.label.toLowerCase().includes('motivo')) {
                input = document.createElement('textarea');
                input.rows = 3;
            } else {
                input = document.createElement('input');
                input.type = 'text';
            }

            // Bind Event
            // OPTIMIZATION: Use 'onchange' instead of 'oninput' so PDF generates 
            // only when user finishes typing a field (Tab/Click away), not every keystroke.
            input.onchange = (e) => this.handleInput(field.key, e.target.value);

            div.appendChild(input);
            container.appendChild(div);
        });
    },

    // --- ACTIONS ---

    handleInput: function (key, value) {
        this.state.formData[key] = value;

        // Debounce generation (Wait 1s for better UX with PDF generation)
        clearTimeout(this.state.debounceTimer);
        this.state.debounceTimer = setTimeout(() => {
            this.generatePreview();
        }, 1000); // Wait 1s after user stops typing
    },

    selectDocument: function (category) {
        this.state.docType = category;
        // Filter templates if they had metadata, currently we show all found in folder
        // Could filter by name matching category... 
        this.goToStep(2);
    },

    selectTemplate: async function (template) {
        this.state.selectedTemplate = template;
        document.getElementById('current-doc-label').textContent = template.name.replace('.docx', '');

        // 1. Fetch Schema
        const schema = await this.fetchSchema(template.name);

        // 2. Build Form
        this.renderForm(schema);

        // 3. Initial Preview (empty or defaults)
        this.generatePreview();

        this.goToStep(3);
    },

    filterCases: function (query) {
        const lower = query.toLowerCase();
        const filtered = this.templates.filter(t => t.name.toLowerCase().includes(lower));
        this.renderCases(filtered);
    },

    goToStep: function (num) {
        document.querySelectorAll('.wizard-step').forEach(el => el.classList.remove('active'));
        document.getElementById('step-' + num).classList.add('active');
        this.state.step = num;
        window.scrollTo(0, 0);
    }
};

window.onload = () => app.init();
