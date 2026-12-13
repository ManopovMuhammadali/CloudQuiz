const questionsHost = document.querySelector('#questions');
const quizForm = document.querySelector('#quiz-form');
const submitButton = document.querySelector('#submit-btn');
const resultHost = document.querySelector('#result');
let questionSet = [];
const instanceHistory = [];

function escapeHTML(value) {
  return String(value).replace(/[&<>"']/g, (char) => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[char]));
}

async function loadQuestions() {
  try {
    const response = await fetch('/api/questions');
    if (!response.ok) throw new Error('Could not load the question set.');
    const data = await response.json();
    questionSet = data.questions;
    document.querySelector('#question-count').textContent = `${String(data.total).padStart(2, '0')} ITEMS`;
    questionsHost.innerHTML = questionSet.map((q, index) => `
      <article class="question">
        <div class="q-top"><span class="q-number">${String(index + 1).padStart(2, '0')}</span><div class="q-title">${escapeHTML(q.question)}</div></div>
        <div class="choices">${Object.entries(q.choices).map(([key, label]) => `
          <label class="choice"><input type="radio" name="${escapeHTML(q.id)}" value="${key}"><span><b>${key}.</b> ${escapeHTML(label)}</span></label>
        `).join('')}</div>
      </article>`).join('');
  } catch (error) {
    questionsHost.textContent = error.message;
  }
}

async function refreshStatus() {
  try {
    const response = await fetch('/api/status', {cache: 'no-store'});
    const data = await response.json();
    document.querySelector('#system-label').textContent = data.database === 'connected' ? 'Cloud services operational' : 'Database needs attention';
    document.querySelector('#app-health').textContent = 'ONLINE';
    document.querySelector('#db-health').textContent = data.database.toUpperCase();
    document.querySelector('#instance-id').textContent = data.instance;
    document.querySelector('#instance-requests').textContent = data.request_count_on_this_instance;
    instanceHistory.unshift(data.instance);
    if (instanceHistory.length > 12) instanceHistory.pop();
    document.querySelector('#instance-history').innerHTML = [...new Set(instanceHistory)].map((id) => `<span class="instance-chip">${escapeHTML(id.slice(-8))}</span>`).join('');
  } catch (_) {
    document.querySelector('#system-label').textContent = 'Cloud service unavailable';
    document.querySelector('#app-health').textContent = 'OFFLINE';
    document.querySelector('#app-health').className = '';
    document.querySelector('#db-health').textContent = 'UNKNOWN';
  }
}

async function refreshLeaderboard() {
  try {
    const response = await fetch('/api/leaderboard');
    const data = await response.json();
    const host = document.querySelector('#leaderboard');
    if (!data.attempts.length) {
      host.innerHTML = '<div class="muted">No submissions yet. Be the first.</div>';
      return;
    }
    host.innerHTML = data.attempts.slice(0, 5).map((item, index) => `
      <div class="leader-item"><span class="leader-name">${index + 1}. ${escapeHTML(item.student_name)}</span><strong class="leader-score">${item.score}/${item.total}</strong></div>
    `).join('');
  } catch (_) {
    document.querySelector('#leaderboard').innerHTML = '<div class="muted">Results temporarily unavailable.</div>';
  }
}

quizForm.addEventListener('submit', async (event) => {
  event.preventDefault();
  if (!questionSet.length) return;
  const studentName = document.querySelector('#student-name').value.trim();
  const answers = {};
  for (const question of questionSet) {
    const selected = quizForm.querySelector(`input[name="${question.id}"]:checked`);
    if (selected) answers[question.id] = selected.value;
  }
  submitButton.disabled = true;
  submitButton.textContent = 'Saving result...';
  try {
    const response = await fetch('/api/attempts', {
      method: 'POST', headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({student_name: studentName, answers})
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || 'Submission failed.');
    resultHost.classList.remove('hidden');
    resultHost.innerHTML = `
      <div class="section-kicker">SUBMISSION SAVED · ATTEMPT #${data.id}</div>
      <h3>Well done, ${escapeHTML(data.student_name)}.</h3>
      <div class="result-score">${data.score}/${data.total} <span style="font-size:14px;color:#a7bdd8">· ${data.percentage}%</span></div>
      <p>Your result has been written to the shared database. The review is below.</p>
      ${data.review.map((item, index) => `<div class="review-item">Q${index + 1}: ${item.correct ? '<strong>Correct</strong>' : `<strong style="color:#ffb1b8">Incorrect</strong>`} · Correct answer: <b>${item.correct_answer}</b><br>${escapeHTML(item.explanation)}</div>`).join('')}
    `;
    await refreshLeaderboard();
    resultHost.scrollIntoView({behavior: 'smooth', block: 'start'});
  } catch (error) {
    resultHost.classList.remove('hidden');
    resultHost.innerHTML = `<h3>Could not save your attempt</h3><p>${escapeHTML(error.message)}</p>`;
  } finally {
    submitButton.disabled = false;
    submitButton.innerHTML = 'Submit answers <span>→</span>';
  }
});

loadQuestions();
refreshStatus();
refreshLeaderboard();
setInterval(refreshStatus, 1800);
setInterval(refreshLeaderboard, 12000);
