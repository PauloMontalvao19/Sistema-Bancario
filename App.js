const API_BASE = window.location.origin === 'null' ? 'http://127.0.0.1:5000' : window.location.origin;

function showMessage(text, type = 'info') {
  const messageBox = document.getElementById('message-box');
  messageBox.textContent = text;
  messageBox.className = `message message-${type}`;
}

function scrollToSection(sectionId) {
  const section = document.getElementById(sectionId);
  if (section) {
    section.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
}

async function apiRequest(path, method = 'GET', body = null) {
  const url = `${API_BASE}${path}`;
  const options = {
    method,
    headers: {
      'Content-Type': 'application/json',
    },
  };

  if (body !== null) {
    options.body = JSON.stringify(body);
  }

  const response = await fetch(url, options);
  const data = await response.json();

  if (!response.ok) {
    throw data;
  }

  return data;
}

async function renderAccounts() {
  const accountList = document.getElementById('account-list');
  accountList.innerHTML = 'Carregando contas...';

  try {
    const response = await apiRequest('/contas');
    const contas = response.contas || [];

    if (contas.length === 0) {
      accountList.textContent = 'Nenhuma conta cadastrada ainda.';
      return;
    }

    accountList.innerHTML = contas
      .map(
        (conta) =>
          `<div class="account-card"><strong>${conta.titular}</strong><br>Número: ${conta.numero}<br>Saldo: R$ ${conta.saldo.toFixed(2)}</div>`
      )
      .join('');
  } catch (error) {
    accountList.textContent = 'Erro ao carregar contas.';
    console.error(error);
  }
}

async function createAccount(event) {
  event.preventDefault();
  const numero = document.getElementById('create-account-number').value.trim();
  const titular = document.getElementById('create-account-holder').value.trim();

  if (!numero || !titular) {
    showMessage('Preencha número e titular antes de criar a conta.', 'error');
    return;
  }

  try {
    await apiRequest('/contas', 'POST', { numero, titular });
    showMessage(`Conta ${numero} criada com sucesso.`, 'success');
    event.target.reset();
    renderAccounts();
  } catch (error) {
    showMessage(error.erro || 'Erro ao criar conta.', 'error');
  }
}

async function checkBalance(event) {
  event.preventDefault();
  const numero = document.getElementById('balance-account-number').value.trim();

  if (!numero) {
    showMessage('Informe o número da conta para consultar o saldo.', 'error');
    return;
  }

  try {
    const response = await apiRequest(`/contas/${numero}/saldo`);
    showMessage(`Saldo da conta ${numero}: R$ ${response.saldo.toFixed(2)}`, 'success');
  } catch (error) {
    showMessage(error.erro || 'Erro ao consultar saldo.', 'error');
  }
}

async function deposit(event) {
  event.preventDefault();
  const numero = document.getElementById('deposit-account-number').value.trim();
  const valor = Number(document.getElementById('deposit-amount').value);

  if (!numero || isNaN(valor) || valor <= 0) {
    showMessage('Informe conta e valor de depósito válidos.', 'error');
    return;
  }

  try {
    const response = await apiRequest(`/contas/${numero}/deposito`, 'POST', { valor });
    showMessage(response.mensagem || `Depósito de R$ ${valor.toFixed(2)} realizado em ${numero}.`, 'success');
    event.target.reset();
    renderAccounts();
  } catch (error) {
    showMessage(error.erro || 'Erro ao realizar depósito.', 'error');
  }
}

async function withdraw(event) {
  event.preventDefault();
  const numero = document.getElementById('withdraw-account-number').value.trim();
  const valor = Number(document.getElementById('withdraw-amount').value);

  if (!numero || isNaN(valor) || valor <= 0) {
    showMessage('Informe conta e valor de saque válidos.', 'error');
    return;
  }

  try {
    const response = await apiRequest(`/contas/${numero}/saque`, 'POST', { valor });
    showMessage(response.mensagem || `Saque de R$ ${valor.toFixed(2)} realizado.`, 'success');
    event.target.reset();
    renderAccounts();
  } catch (error) {
    showMessage(error.erro || 'Erro ao realizar saque.', 'error');
  }
}

async function transfer(event) {
  event.preventDefault();
  const origem = document.getElementById('transfer-from').value.trim();
  const destino = document.getElementById('transfer-to').value.trim();
  const valor = Number(document.getElementById('transfer-amount').value);

  if (!origem || !destino || isNaN(valor) || valor <= 0) {
    showMessage('Informe origem, destino e valor válidos para transferência.', 'error');
    return;
  }

  try {
    const response = await apiRequest('/transferencia', 'POST', {
      origem,
      destino,
      valor,
    });
    showMessage(response.mensagem || 'Transferência realizada com sucesso.', 'success');
    event.target.reset();
    renderAccounts();
  } catch (error) {
    showMessage(error.erro || 'Erro ao realizar transferência.', 'error');
  }
}

document.addEventListener('DOMContentLoaded', () => {
  document.getElementById('create-account-form').addEventListener('submit', createAccount);
  document.getElementById('check-balance-form').addEventListener('submit', checkBalance);
  document.getElementById('deposit-form').addEventListener('submit', deposit);
  document.getElementById('withdraw-form').addEventListener('submit', withdraw);
  document.getElementById('transfer-form').addEventListener('submit', transfer);
  renderAccounts();
});