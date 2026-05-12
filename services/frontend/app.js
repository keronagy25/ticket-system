const TICKET_SERVICE = '/api/tickets';
const REPORT_SERVICE = '/api/reports';
const SUPPORT_SERVICE = '/api/support';

function showSection(name) {
    document.querySelectorAll('.section').forEach(s => s.classList.add('hidden'));
    document.getElementById(name).classList.remove('hidden');
    if (name === 'tickets') loadTickets();
    if (name === 'reports') loadReports();
    if (name === 'agent') loadAgentTickets();
}

document.getElementById('createForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    const ticket = {
        title: document.getElementById('title').value,
        description: document.getElementById('description').value,
        customer_email: document.getElementById('email').value,
        priority: document.getElementById('priority').value
    };
    try {
        const res = await fetch(`${TICKET_SERVICE}/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(ticket)
        });
        const data = await res.json();
        if (res.ok) {
            document.getElementById('createMessage').innerHTML = `<p class="success">✅ Ticket #${data.id} created successfully!</p>`;
            document.getElementById('createForm').reset();
        } else {
            document.getElementById('createMessage').innerHTML = `<p class="error">❌ Error: ${data.detail}</p>`;
        }
    } catch (err) {
        document.getElementById('createMessage').innerHTML = `<p class="error">❌ Could not connect to server.</p>`;
    }
});

async function getResponses(ticketId) {
    try {
        const res = await fetch(`${SUPPORT_SERVICE}/responses/${ticketId}`);
        const responses = await res.json();
        if (responses.length === 0) return '<p><small>No responses yet.</small></p>';
        return `
            <div style="margin-top:10px; border-top: 1px solid #ddd; padding-top:10px;">
                <strong>💬 Responses:</strong>
                ${responses.map(r => `
                    <div style="background:#f0f0f0; padding:8px; margin:5px 0; border-radius:5px;">
                        <small><strong>${r.agent_email}</strong> — ${new Date(r.created_at).toLocaleString()}</small>
                        <p>${r.message}</p>
                    </div>
                `).join('')}
            </div>
        `;
    } catch {
        return '';
    }
}

async function loadTickets() {
    const list = document.getElementById('ticketsList');
    list.innerHTML = '<p>Loading...</p>';
    try {
        const res = await fetch(`${TICKET_SERVICE}/`);
        const tickets = await res.json();
        if (tickets.length === 0) { list.innerHTML = '<p>No tickets found.</p>'; return; }
        const cards = await Promise.all(tickets.map(async t => {
            const responses = await getResponses(t.id);
            return `
                <div class="ticket-card">
                    <h4>#${t.id} - ${t.title}</h4>
                    <p>${t.description}</p>
                    <p><strong>Email:</strong> ${t.customer_email}</p>
                    <p><strong>Assigned to:</strong> ${t.assigned_to || 'Unassigned'}</p>
                    <span class="badge badge-${t.status}">${t.status}</span>
                    <span class="badge badge-${t.priority}">${t.priority}</span>
                    <p><small>Created: ${new Date(t.created_at).toLocaleString()}</small></p>
                    ${responses}
                </div>
            `;
        }));
        list.innerHTML = cards.join('');
    } catch (err) {
        list.innerHTML = '<p class="error">❌ Could not load tickets.</p>';
    }
}

async function loadAgentTickets() {
    const list = document.getElementById('agentTicketsList');
    list.innerHTML = '<p>Loading...</p>';
    try {
        const res = await fetch(`${TICKET_SERVICE}/`);
        const tickets = await res.json();
        if (tickets.length === 0) { list.innerHTML = '<p>No tickets found.</p>'; return; }
        const cards = await Promise.all(tickets.map(async t => {
            const responses = await getResponses(t.id);
            return `
                <div class="ticket-card">
                    <h4>#${t.id} - ${t.title}</h4>
                    <p>${t.description}</p>
                    <p><strong>Customer:</strong> ${t.customer_email}</p>
                    <p><strong>Assigned to:</strong> ${t.assigned_to || 'Unassigned'}</p>
                    <span class="badge badge-${t.status}">${t.status}</span>
                    <span class="badge badge-${t.priority}">${t.priority}</span>
                    <p><small>Created: ${new Date(t.created_at).toLocaleString()}</small></p>
                    ${responses}
                </div>
            `;
        }));
        list.innerHTML = cards.join('');
    } catch (err) {
        list.innerHTML = '<p class="error">❌ Could not load tickets.</p>';
    }
}

async function assignTicket() {
    const ticketId = document.getElementById('assignTicketId').value;
    const agentEmail = document.getElementById('agentEmail').value;
    const msg = document.getElementById('agentMessage');
    if (!ticketId || !agentEmail) {
        msg.innerHTML = '<p class="error">❌ Please fill in Ticket ID and Agent Email.</p>';
        return;
    }
    try {
        const res = await fetch(`${SUPPORT_SERVICE}/assign/${ticketId}?agent_email=${agentEmail}`, { method: 'POST' });
        if (res.ok) {
            msg.innerHTML = `<p class="success">✅ Ticket #${ticketId} assigned to ${agentEmail}</p>`;
            loadAgentTickets();
        } else {
            const data = await res.json();
            msg.innerHTML = `<p class="error">❌ Error: ${data.detail}</p>`;
        }
    } catch (err) {
        msg.innerHTML = '<p class="error">❌ Could not connect to server.</p>';
    }
}

async function respondToTicket() {
    const ticketId = document.getElementById('responseTicketId').value;
    const agentEmail = document.getElementById('responseAgentEmail').value;
    const message = document.getElementById('responseMessage').value;
    const msg = document.getElementById('agentMessage');
    if (!ticketId || !agentEmail || !message) {
        msg.innerHTML = '<p class="error">❌ Please fill in all fields.</p>';
        return;
    }
    try {
        const res = await fetch(`${SUPPORT_SERVICE}/responses/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ ticket_id: parseInt(ticketId), agent_email: agentEmail, message: message })
        });
        if (res.ok) {
            msg.innerHTML = `<p class="success">✅ Response sent for Ticket #${ticketId}</p>`;
            document.getElementById('responseMessage').value = '';
            loadAgentTickets();
        } else {
            const data = await res.json();
            msg.innerHTML = `<p class="error">❌ Error: ${data.detail}</p>`;
        }
    } catch (err) {
        msg.innerHTML = '<p class="error">❌ Could not connect to server.</p>';
    }
}

async function resolveTicket() {
    const ticketId = document.getElementById('resolveTicketId').value;
    const msg = document.getElementById('agentMessage');
    if (!ticketId) {
        msg.innerHTML = '<p class="error">❌ Please enter a Ticket ID.</p>';
        return;
    }
    try {
        const res = await fetch(`${SUPPORT_SERVICE}/resolve/${ticketId}`, { method: 'POST' });
        if (res.ok) {
            msg.innerHTML = `<p class="success">✅ Ticket #${ticketId} marked as resolved!</p>`;
            loadAgentTickets();
        } else {
            const data = await res.json();
            msg.innerHTML = `<p class="error">❌ Error: ${data.detail}</p>`;
        }
    } catch (err) {
        msg.innerHTML = '<p class="error">❌ Could not connect to server.</p>';
    }
}

async function loadReports() {
    const list = document.getElementById('reportsList');
    list.innerHTML = '<p>Loading...</p>';
    try {
        const res = await fetch(`${REPORT_SERVICE}/summary`);
        const summary = await res.json();
        const byStatus = await (await fetch(`${REPORT_SERVICE}/by-status`)).json();
        const byPriority = await (await fetch(`${REPORT_SERVICE}/by-priority`)).json();
        list.innerHTML = `
            <div class="report-card">
                <h3>📊 Summary</h3>
                <p>Total Tickets: <strong>${summary.total}</strong></p>
                <p>Open: <strong>${summary.open}</strong></p>
                <p>Resolved: <strong>${summary.resolved}</strong></p>
            </div>
            <div class="report-card">
                <h3>📈 By Status</h3>
                ${byStatus.map(s => `<p>${s.status}: <strong>${s.count}</strong></p>`).join('')}
            </div>
            <div class="report-card">
                <h3>🎯 By Priority</h3>
                ${byPriority.map(p => `<p>${p.priority}: <strong>${p.count}</strong></p>`).join('')}
            </div>
        `;
    } catch (err) {
        list.innerHTML = '<p class="error">❌ Could not load reports.</p>';
    }
}
