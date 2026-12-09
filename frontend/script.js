 const API_BASE = "http://127.0.0.1:8000/api/v1";
    let score = 0;
    let totalQuestions = 0;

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
      statusMsg.textContent = "Extracting text, computing TF-IDF, and generating quiz...";

      try {
        const res = await fetch(`${API_BASE}/upload-pdf`, {
          method: "POST",
          body: formData
        });

        const data = await res.json();
        if (!res.ok) throw new Error(data.detail || "Upload failed");

        renderResults(data);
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

      // Keywords
      const kwBox = document.getElementById("keywordsBox");
      kwBox.innerHTML = data.top_keywords
        .map(k => `<span class="badge">${k.keyword} (${k.score})</span>`)
        .join("");

      // Flashcards
      const fcBox = document.getElementById("flashcardsBox");
      fcBox.innerHTML = data.flashcards.map((fc, idx) => `
        <div class="flashcard" onclick="this.classList.toggle('revealed')">
          <div><strong>Q${idx + 1}:</strong> ${fc.front}</div>
          <div class="answer">Answer: ${fc.back}</div>
        </div>
      `).join("");

      // MCQs
      score = 0;
      totalQuestions = data.mcqs.length;
      updateScore();

      const mcqBox = document.getElementById("mcqsBox");
      mcqBox.innerHTML = "";

      data.mcqs.forEach((mcq, qIdx) => {
        const itemDiv = document.createElement("div");
        itemDiv.className = "mcq-item";
        itemDiv.innerHTML = `<div><strong>${qIdx + 1}.</strong> ${mcq.question}</div>`;

        const optsDiv = document.createElement("div");
        optsDiv.className = "options";

        mcq.options.forEach(opt => {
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

    function handleAnswer(selectedBtn, optsDiv, chosen, correct) {
      const buttons = optsDiv.querySelectorAll("button");
      buttons.forEach(b => {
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
      document.getElementById("scoreDisplay").textContent = `Score: ${score} / ${totalQuestions}`;
    }