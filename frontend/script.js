const API_BASE = "http://127.0.0.1:8000/api/v1";
let score = 0;
let totalQuestions = 0;
let currentMcqs = [];

// Load saved SQLite documents when the page opens
window.addEventListener("DOMContentLoaded", () => {
  fetchSavedDocuments();

  const pdfInput = document.getElementById("pdfInput");
  pdfInput.addEventListener("change", () => {
    const name = pdfInput.files.length
      ? pdfInput.files[0].name
      : "Choose Loksewa Study PDF...";
    document.getElementById("fileNameDisplay").textContent = name;
  });
});

async function fetchSavedDocuments() {
  const select = document.getElementById("savedDocsSelect");
  try {
    const res = await fetch(`${API_BASE}/documents`);
    if (!res.ok) return;
    const docs = await res.json();

    select.innerHTML = `<option value="">-- Select a saved document (${docs.length}) --</option>`;
    docs.forEach((doc) => {
      const opt = document.createElement("option");
      opt.value = doc.id;
      opt.textContent = `#${doc.id} — ${doc.filename} (${doc.flashcard_count} cards)`;
      select.appendChild(opt);
    });
  } catch (err) {
    console.warn("Could not fetch saved documents:", err);
  }
}

async function loadSavedDocument(docId) {
  if (!docId) return;
  const statusMsg = document.getElementById("statusMsg");
  statusMsg.textContent = "Loading saved study deck from SQLite...";

  try {
    const res = await fetch(`${API_BASE}/documents/${docId}/flashcards`);
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Failed to load document");

    // Build quick practice MCQs from saved flashcards so history decks are playable too
    const terms = data.flashcards.map((fc) => fc.back);
    const derivedMcqs =
      data.flashcards.length >= 4
        ? data.flashcards.map((fc) => {
            const distractors = terms.filter((t) => t !== fc.back).slice(0, 3);
            const options = [...distractors, fc.back].sort(
              () => Math.random() - 0.5,
            );
            return {
              question: fc.front,
              options,
              correct_answer: fc.back,
            };
          })
        : [];

    renderResults({
      summary: data.summary,
      top_keywords: [],
      flashcards: data.flashcards,
      mcqs: derivedMcqs,
    });

    statusMsg.textContent = `Loaded "${data.filename}" from SQLite history.`;
  } catch (err) {
    statusMsg.textContent = `Error: ${err.message}`;
  }
}

async function uploadPDF() {
  const fileInput = document.getElementById("pdfInput");
  const statusMsg = document.getElementById("statusMsg");
  const uploadBtn = document.getElementById("uploadBtn");

  if (!fileInput.files.length) {
    statusMsg.textContent = "Please select a PDF file first.";
    return;
  }

  const formData = new FormData();
  formData.append("file", fileInput.files[0]);

  uploadBtn.disabled = true;
  statusMsg.textContent =
    "Extracting text, computing TF-IDF, and generating quiz...";

  try {
    const res = await fetch(`${API_BASE}/upload-pdf`, {
      method: "POST",
      body: formData,
    });

    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Upload failed");

    renderResults(data);
    await fetchSavedDocuments();
    statusMsg.textContent = `Processed "${data.filename}" (Saved as Document #${data.document_id})`;
  } catch (err) {
    statusMsg.textContent = `Error: ${err.message}`;
  } finally {
    uploadBtn.disabled = false;
  }
}

function renderResults(data) {
  document.getElementById("results").style.display = "block";
  document.getElementById("summaryText").textContent = data.summary;

  // Keywords (hide section if loading from history without keyword scores)
  const kwSection = document.getElementById("keywordsSection");
  const kwBox = document.getElementById("keywordsBox");
  if (data.top_keywords && data.top_keywords.length > 0) {
    if (kwSection) kwSection.style.display = "block";
    kwBox.innerHTML = data.top_keywords
      .map((k) => `<span class="badge">${k.keyword} (${k.score})</span>`)
      .join("");
  } else if (kwSection) {
    kwSection.style.display = "none";
  }

  // Flashcards
  const fcBox = document.getElementById("flashcardsBox");
  fcBox.innerHTML = data.flashcards
    .map(
      (fc, idx) => `
    <div class="flashcard" onclick="this.classList.toggle('revealed')">
      <div><strong>Q${idx + 1}:</strong> ${fc.front}</div>
      <div class="answer">Answer: ${fc.back}</div>
    </div>
  `,
    )
    .join("");

  // MCQs
  currentMcqs = data.mcqs || [];
  renderMcqs(currentMcqs);
}

function renderMcqs(mcqs) {
  const mcqCard = document.getElementById("mcqCard");
  const mcqBox = document.getElementById("mcqsBox");

  if (!mcqs.length) {
    mcqCard.style.display = "none";
    return;
  }

  mcqCard.style.display = "block";
  score = 0;
  totalQuestions = mcqs.length;
  updateScore();
  mcqBox.innerHTML = "";

  mcqs.forEach((mcq, qIdx) => {
    const itemDiv = document.createElement("div");
    itemDiv.className = "mcq-item";
    itemDiv.innerHTML = `<div><strong>${qIdx + 1}.</strong> ${mcq.question}</div>`;

    const optsDiv = document.createElement("div");
    optsDiv.className = "options";

    // Shuffle options on each render so Retry Quiz mixes them up
    const shuffledOptions = [...mcq.options].sort(() => Math.random() - 0.5);

    shuffledOptions.forEach((opt) => {
      const btn = document.createElement("button");
      btn.className = "opt-btn";
      btn.textContent = opt;
      btn.onclick = () => handleAnswer(btn, optsDiv, opt, mcq.correct_answer);
      optsDiv.appendChild(btn);
    });

    itemDiv.appendChild(optsDiv);
    mcqBox.appendChild(itemDiv);
  });
}

function retryQuiz() {
  if (currentMcqs.length) {
    renderMcqs(currentMcqs);
  }
}

function handleAnswer(selectedBtn, optsDiv, chosen, correct) {
  const buttons = optsDiv.querySelectorAll("button");
  buttons.forEach((b) => {
    b.disabled = true;
    if (b.textContent === correct) b.classList.add("correct");
  });

  if (chosen === correct) {
    score++;
    updateScore();
  } else {
    selectedBtn.classList.add("wrong");
  }
}

function updateScore() {
  document.getElementById("scoreDisplay").textContent =
    `Score: ${score} / ${totalQuestions}`;
}
