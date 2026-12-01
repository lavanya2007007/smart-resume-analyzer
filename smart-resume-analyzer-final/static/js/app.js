// app.js - CHANGE THIS to change what happens in the browser
// It sends the resume to /analyze and draws the results.

async function loadSample(name) {
  const res = await fetch('/sample/' + name);
  const data = await res.json();
  document.getElementById('resumeText').value = data.text;
}

async function analyze() {
  const status = document.getElementById('status');
  status.textContent = 'Analyzing...';
  const form = new FormData();
  const text = document.getElementById('resumeText').value;
  const file = document.getElementById('pdfFile').files[0];
  if (file) form.append('resume_file', file);
  form.append('resume_text', text);

  const res = await fetch('/analyze', { method: 'POST', body: form });
  const data = await res.json();
  if (data.error) { status.textContent = data.error; return; }
  status.textContent = '';
  showResults(data);
}

function showResults(data) {
  document.getElementById('results').classList.remove('hidden');
  const p = data.parsed;
  document.getElementById('atsScore').textContent = p.ats_score;
  document.getElementById('atsBreakdown').textContent =
    `Checklist ${p.ats_breakdown.checklist}/70 + Skills ${p.ats_breakdown.skills}/20 + Length ${p.ats_breakdown.length}/10`;
  document.getElementById('atsList').innerHTML = p.ats_checklist
    .map(c => `<li>${c.passed ? '✅' : '❌'} ${c.item}</li>`).join('');
  document.getElementById('rName').textContent = p.name || '-';
  document.getElementById('rEmail').textContent = p.email || '-';
  document.getElementById('rSkills').textContent = p.skills.join(', ');

  // Jobs
  document.getElementById('jobs').innerHTML = data.matched_jobs.map(j => `
    <div class="job">
      <strong>${j.title}</strong> — ${j.company}, ${j.location} — <strong>${j.match_percent}%</strong>
      <div class="bar"><div style="width:${j.match_percent}%"></div></div>
      <p>Have: ${j.matched_skills.map(s => `<span class="tag">${s}</span>`).join(' ') || '—'}</p>
      <p>Missing: ${j.missing_skills.map(s => `<span class="tag missing">${s}</span>`).join(' ') || 'None — apply now!'}</p>
    </div>`).join('');

  // Skill gap for top job
  const top = data.matched_jobs[0];
  document.getElementById('gapHave').textContent = top.matched_skills.join(', ') || '—';
  document.getElementById('gapMissing').textContent = top.missing_skills.join(', ') || 'None';

  // Recommendations + roadmap
  const r = data.recommendations;
  document.getElementById('recText').textContent = r.best_role_advice + ' Next roles: ' + r.next_roles.join(', ');
  document.getElementById('roadmap').innerHTML = r.roadmap.map(w => `
    <div class="job"><strong>Week ${w.week}:</strong> ${w.skills.join(', ')}
    <br>${w.tasks.join('<br>')}
    <br><em>For roles: ${w.for_roles.join(', ')}</em></div>`).join('');
}
