const $ = (selector) => document.querySelector(selector);
const state = { careers: [], selectedCareer: null, interview: null, mockIndex: 0 };
const toast = (message, error = false) => {
  const element = $("#toast");
  element.textContent = message;
  element.classList.toggle("error", error);
  element.classList.add("show");
  clearTimeout(toast.timer);
  toast.timer = setTimeout(() => element.classList.remove("show"), 3200);
};

async function api(url, body) {
  const response = await fetch(url, {
    method: body === undefined ? "GET" : "POST",
    headers: body === undefined ? {} : { "Content-Type": "application/json" },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || "Something went wrong.");
  return data;
}

function escapeHtml(value) {
  return String(value ?? "").replace(/[&<>"']/g, (char) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
  })[char]);
}

function setLoading(button, loading, text) {
  if (loading) {
    button.dataset.original = button.innerHTML;
    button.disabled = true;
    button.innerHTML = `<span class="loading-spinner"></span> ${text}`;
  } else {
    button.disabled = false;
    if (button.dataset.original) button.innerHTML = button.dataset.original;
  }
}

function updateMode(label) {
  $("#modeBadge").innerHTML = `<span></span> ${escapeHtml(label || "Offline demo")}`;
}

function renderProfile(profile) {
  $("#profileEmpty").classList.add("hidden");
  $("#profileResult").classList.remove("hidden");
  $("#profileEducation").textContent = profile.education || "Not specified";
  $("#profileExperience").textContent = profile.experience || "Early-career";
  $("#strengthList").innerHTML = (profile.strengths || []).map((item) => `<li>${escapeHtml(item)}</li>`).join("");
  $("#weaknessList").innerHTML = (profile.weaknesses || []).map((item) => `<li>${escapeHtml(item)}</li>`).join("");
  const technical = profile.technical_skills || [];
  $("#skillCount").innerHTML = `${technical.length}<small> skills</small>`;
  $("#softSkillCount").textContent = `${(profile.soft_skills || []).length} soft skills`;
  $("#skillChips").innerHTML = technical.length
    ? technical.slice(0, 7).map((skill) => `<span class="skill-chip">${escapeHtml(skill)}</span>`).join("")
    : '<span class="muted-chip">No technical skills detected yet</span>';
  const readiness = Math.min(93, Math.max(34, 36 + technical.length * 7 + (profile.project_references || 0) * 3));
  $("#readinessValue").textContent = `${readiness}%`;
  $("#readinessRing").style.background = `conic-gradient(#d43b45 ${readiness * 3.6}deg,#e8e8eb 0deg)`;
  $("#readinessLabel").textContent = readiness >= 65 ? "A strong foundation" : "Potential in progress";
  $("#readinessHint").textContent = `${technical.length} skills and ${profile.project_references || 0} project signals`;
  $("#readinessSignal").textContent = readiness >= 65 ? "Strong signal" : "Growing";
  $("#heroReadiness").innerHTML = `${readiness}% <small>to start</small>`;
  $("#updatedText").textContent = "Just now";
  const activity = [
    ["Resume Analyzer", "Profile and strengths mapped"],
    ["Career Recommender", "5 career paths ranked"],
  ];
  $("#activityList").innerHTML = activity.map(([agent, detail]) => `<div class="activity-row"><span class="activity-icon"><i class="bi bi-robot"></i></span><span><b>${agent}</b><small>${detail}</small></span><span class="activity-time">DONE</span></div>`).join("");
  if (state.aiNote) {
    $("#aiNote").textContent = `AI coach: ${state.aiNote}`;
    $("#aiNote").classList.remove("hidden");
  } else $("#aiNote").classList.add("hidden");
}

function renderCareers(careers) {
  state.careers = careers || [];
  $("#careerCount").textContent = `${state.careers.length} CAREER PATHS`;
  $("#careersGrid").innerHTML = state.careers.map((career, index) => `
    <article class="career-card ${state.selectedCareer?.id === career.id ? "selected" : ""}" data-career="${escapeHtml(career.id)}" tabindex="0" role="button" aria-label="Select ${escapeHtml(career.title)}">
      ${state.selectedCareer?.id === career.id ? '<span class="career-selected-label">SELECTED</span>' : ""}
      <span class="career-icon"><i class="bi ${escapeHtml(career.icon)}"></i></span>
      <div class="career-category">${escapeHtml(career.category)}</div>
      <h3>${escapeHtml(career.title)}</h3><p>${escapeHtml(career.description)}</p>
      <div class="career-match"><span>SUITABILITY</span><b>${career.suitability}%</b></div>
      <div class="match-track"><span style="width:${career.suitability}%"></span></div>
      <span class="career-select">${state.selectedCareer?.id === career.id ? "Your selected path" : "Explore this path"} <i class="bi bi-arrow-right"></i></span>
    </article>`).join("");
  $("#careersGrid").querySelectorAll(".career-card").forEach((card) => {
    const select = () => selectCareer(card.dataset.career);
    card.addEventListener("click", select);
    card.addEventListener("keydown", (event) => {
      if (event.key === "Enter" || event.key === " ") { event.preventDefault(); select(); }
    });
  });
}

async function selectCareer(id) {
  try {
    const result = await api("/api/career/select", { career_id: id });
    state.selectedCareer = result.selected_career;
    state.skillGap = result.skill_gap;
    $("#heroNextMove").textContent = result.selected_career.title;
    renderCareers(state.careers);
    renderGap(result.skill_gap);
    $("#roadmapEmpty").classList.remove("hidden");
    $("#roadmapWeeks").innerHTML = "";
    $("#roadmapProgress").classList.add("hidden");
    $("#interviewEmpty").classList.remove("hidden");
    $("#interviewContent").classList.add("hidden");
    state.interview = null;
    toast(`${result.selected_career.title} selected. Your skill map is ready.`);
    $("#skills").scrollIntoView({ behavior: "smooth", block: "start" });
  } catch (error) { toast(error.message, true); }
}

function renderGap(gap) {
  $("#gapEmpty").classList.add("hidden");
  $("#gapContent").classList.remove("hidden");
  $("#gapCareerTitle").textContent = `${gap.career_title} skill coverage`;
  $("#coverageValue").textContent = `${gap.coverage}%`;
  $("#coverageSummary").textContent = gap.summary;
  requestAnimationFrame(() => { $("#coverageBar").style.width = `${gap.coverage}%`; });
  $("#matchedSkills").innerHTML = gap.matched_skills.length
    ? gap.matched_skills.map((skill) => `<span class="matched-pill"><i class="bi bi-check2"></i> ${escapeHtml(skill)}</span>`).join("")
    : '<span class="muted-chip">No required skills detected in the resume yet</span>';
  const levels = gap.by_level || {};
  $("#gapLevels").innerHTML = Object.entries(levels).map(([level, skills]) => `
    <div class="gap-level"><span class="level-label">${level}</span><div class="level-skills">${skills.length ? skills.map((skill) => `<span class="gap-pill">${escapeHtml(skill)}</span>`).join("") : '<span class="no-gaps">All set</span>'}</div></div>`).join("");
}

function renderRoadmap(roadmap) {
  $("#roadmapEmpty").classList.add("hidden");
  $("#roadmapWeeks").innerHTML = roadmap.weeks.map((week) => `
    <article class="week-card">
      <header class="week-header"><span class="week-number">0${week.week}</span><span><h3>Week ${week.week} · ${escapeHtml(week.theme)}</h3><p>${escapeHtml(week.objective)}</p></span></header>
      <div class="week-project"><i class="bi bi-stars"></i>${escapeHtml(week.project)}</div>
      <div class="task-list">${week.tasks.map((task) => `
        <label class="task-row ${task.done ? "done" : ""}"><input type="checkbox" data-task="${escapeHtml(task.id)}" ${task.done ? "checked" : ""}><span><b>Day ${task.day}</b> · ${escapeHtml(task.title)}</span></label>`).join("")}
      </div>
    </article>`).join("");
  $("#roadmapWeeks").querySelectorAll("[data-task]").forEach((checkbox) => {
    checkbox.addEventListener("change", async () => {
      checkbox.disabled = true;
      try {
        const result = await api("/api/tasks/complete", { task_id: checkbox.dataset.task, done: checkbox.checked });
        checkbox.closest(".task-row").classList.toggle("done", checkbox.checked);
        $("#roadmapProgressValue").textContent = `${result.progress}%`;
      } catch (error) { checkbox.checked = !checkbox.checked; toast(error.message, true); }
      finally { checkbox.disabled = false; }
    });
  });
  $("#roadmapProgress").classList.remove("hidden");
  $("#roadmapProgressValue").textContent = `${roadmap.progress || 0}%`;
}

function renderInterview(interview) {
  state.interview = interview;
  $("#interviewEmpty").classList.add("hidden");
  $("#interviewContent").classList.remove("hidden");
  $("#interviewCount").textContent = `${interview.questions.length} QUESTIONS · ${interview.career_title.toUpperCase()}`;
  $("#questionList").innerHTML = interview.questions.map((question) => `
    <article class="question-card">
      <div class="question-top"><span class="question-num">Q${String(question.number).padStart(2, "0")}</span><span class="question-type">${escapeHtml(question.type)}</span><button type="button" data-reveal="${escapeHtml(question.id)}">Reveal answer <i class="bi bi-chevron-down"></i></button></div>
      <p class="question-text">${escapeHtml(question.question)}</p>
      <div class="answer-box hidden" id="answer-${escapeHtml(question.id)}"><b>SUGGESTED ANSWER</b><p>${escapeHtml(question.answer)}</p><b>WHY IT WORKS</b><p>${escapeHtml(question.explanation)}</p></div>
    </article>`).join("");
  $("#questionList").querySelectorAll("[data-reveal]").forEach((button) => {
    button.addEventListener("click", () => {
      const box = $(`#answer-${CSS.escape(button.dataset.reveal)}`);
      box.classList.toggle("hidden");
      button.innerHTML = box.classList.contains("hidden") ? 'Reveal answer <i class="bi bi-chevron-down"></i>' : 'Hide answer <i class="bi bi-chevron-up"></i>';
    });
  });
}

$("#resumeFile").addEventListener("change", async (event) => {
  const file = event.target.files[0];
  if (!file) return;
  $("#uploadTitle").textContent = file.name;
  $("#uploadHint").textContent = "Ready to analyze";
  const form = new FormData();
  form.append("resume", file);
  try {
    const response = await fetch("/api/upload", { method: "POST", body: form });
    const result = await response.json();
    if (!response.ok) throw new Error(result.error);
    toast(`${result.filename} uploaded securely for this session.`);
  } catch (error) {
    $("#resumeError").textContent = error.message;
    toast(error.message, true);
  }
});

const dropZone = $("#dropZone");
dropZone.addEventListener("dragover", (event) => { event.preventDefault(); dropZone.classList.add("dragover"); });
dropZone.addEventListener("dragleave", () => dropZone.classList.remove("dragover"));
dropZone.addEventListener("drop", (event) => {
  event.preventDefault();
  dropZone.classList.remove("dragover");
  const file = event.dataTransfer.files[0];
  if (!file) return;
  const transfer = new DataTransfer();
  transfer.items.add(file);
  $("#resumeFile").files = transfer.files;
  $("#resumeFile").dispatchEvent(new Event("change"));
});

$("#analyzeButton").addEventListener("click", async () => {
  const button = $("#analyzeButton");
  const resumeText = $("#resumeText").value.trim();
  $("#resumeError").textContent = "";
  setLoading(button, true, "Your agents are connecting the dots");
  try {
    const result = await api("/api/analyze", {
      resume_text: resumeText,
      education: $("#educationInput").value.trim(),
      interests: $("#interestsInput").value.trim(),
      experience_level: "student",
    });
    state.profile = result.profile;
    state.aiNote = result.ai_note;
    state.selectedCareer = null;
    renderProfile(result.profile);
    renderCareers(result.careers);
    updateMode(result.mode_label);
    $("#gapEmpty").classList.remove("hidden");
    $("#gapContent").classList.add("hidden");
    $("#heroNextMove").textContent = "Choose a career";
    $("#activityList").innerHTML = result.agent_activity.map((item) => `<div class="activity-row"><span class="activity-icon"><i class="bi bi-robot"></i></span><span><b>${escapeHtml(item.name)}</b><small>${escapeHtml(item.status)}</small></span><span class="activity-time">DONE</span></div>`).join("");
    $("#careers").scrollIntoView({ behavior: "smooth", block: "start" });
    toast("Profile analyzed. Your career paths are ready.");
  } catch (error) {
    $("#resumeError").textContent = error.message;
    toast(error.message, true);
  } finally { setLoading(button, false); }
});

$("#roadmapButton").addEventListener("click", async () => {
  const button = $("#roadmapButton");
  setLoading(button, true, "Building your learning plan");
  try {
    const roadmap = await api("/api/roadmap", {});
    renderRoadmap(roadmap);
    $("#roadmap").scrollIntoView({ behavior: "smooth", block: "start" });
    toast("Your 30-day learning roadmap is ready.");
  } catch (error) { toast(error.message, true); }
  finally { setLoading(button, false); }
});

$("#interviewButton").addEventListener("click", async () => {
  const button = $("#interviewButton");
  setLoading(button, true, "Preparing your questions");
  try {
    renderInterview(await api("/api/interview", {}));
    $("#interview").scrollIntoView({ behavior: "smooth", block: "start" });
    toast("Your career-specific interview set is ready.");
  } catch (error) { toast(error.message, true); }
  finally { setLoading(button, false); }
});

$("#mockButton").addEventListener("click", () => {
  if (!state.interview?.questions.length) return;
  state.mockIndex = Math.floor(Math.random() * state.interview.questions.length);
  const question = state.interview.questions[state.mockIndex];
  $("#mockPrompt").textContent = question.question;
  $("#mockProgress").textContent = `${question.type} QUESTION · ${question.number} OF ${state.interview.questions.length}`;
  $("#mockProgress").classList.remove("hidden");
  $("#mockAnswer").value = "";
  $("#mockFeedback").classList.add("hidden");
  $("#submitMock").disabled = true;
  $("#mockAnswer").focus();
});
$("#mockAnswer").addEventListener("input", () => { $("#submitMock").disabled = $("#mockAnswer").value.trim().length < 8; });
$("#submitMock").addEventListener("click", () => {
  const question = state.interview?.questions[state.mockIndex];
  if (!question) return;
  $("#mockFeedback").innerHTML = `<b>Nice start — here's a thought to strengthen it:</b><br>${escapeHtml(question.explanation)}<br><br><span style="color:#d4c8f4">Suggested direction: ${escapeHtml(question.answer)}</span>`;
  $("#mockFeedback").classList.remove("hidden");
});

$("#resetButton").addEventListener("click", async () => {
  if (!window.confirm("Start fresh? This clears your profile and roadmap for this session.")) return;
  try {
    await api("/api/reset", {});
    window.location.reload();
  } catch (error) { toast(error.message, true); }
});

document.querySelectorAll(".nav-link").forEach((link) => link.addEventListener("click", () => {
  document.querySelectorAll(".nav-link").forEach((item) => item.classList.remove("active"));
  link.classList.add("active");
}));

async function restoreState() {
  try {
    const saved = await api("/api/state");
    if (!saved.profile) return;
    state.profile = saved.profile;
    state.aiNote = saved.ai_note;
    state.selectedCareer = saved.selected_career || null;
    renderProfile(saved.profile);
    renderCareers(saved.careers || []);
    updateMode(saved.mode_label);
    if (saved.skill_gap) renderGap(saved.skill_gap);
    if (saved.selected_career) $("#heroNextMove").textContent = saved.selected_career.title;
    if (saved.roadmap) renderRoadmap(saved.roadmap);
    if (saved.interview) renderInterview(saved.interview);
  } catch (_error) { /* Fresh sessions can start without saved state. */ }
}
restoreState();
