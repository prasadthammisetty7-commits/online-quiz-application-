let questions = [];
let currentIndex = 0;
let answers = {};

// Fetch questions from backend
fetch("/questions")
  .then(response => response.json())
  .then(data => {
    questions = data;
    loadQuestion();
  })
  .catch(err => {
    console.error("Error loading questions:", err);
  });

// Load current question
function loadQuestion() {
  let q = questions[currentIndex];

  document.getElementById("question").innerText =
    `Q${currentIndex + 1}. ${q.question}`;

  let optionsForm = document.getElementById("options");
  optionsForm.innerHTML = "";

  q.options.forEach(option => {
    let checked = answers[q.id] === option ? "checked" : "";

    optionsForm.innerHTML += `
      <label class="option">
        <input type="radio" name="option" value="${option}" ${checked}
          onchange="saveAnswer(${q.id}, '${option}')">
        ${option}
      </label>
    `;
  });
}

// Save selected answer
function saveAnswer(questionId, option) {
  answers[questionId] = option;
}

// Next question
function next() {
  if (currentIndex < questions.length - 1) {
    currentIndex++;
    loadQuestion();
  }
}

// Previous question
function prev() {
  if (currentIndex > 0) {
    currentIndex--;
    loadQuestion();
  }
}

// Submit quiz
function submitQuiz() {
  if (Object.keys(answers).length === 0) {
    alert("Please answer at least one question before submitting.");
    return;
  }

  fetch("/submit", {
    method: "POST",
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify(answers)
  })
  .then(response => response.json())
  .then(result => {
    document.body.innerHTML = `
      <div style="
        min-height:100vh;
        display:flex;
        align-items:center;
        justify-content:center;
      ">
        <div class="card">
          <h2>Quiz Completed</h2>
          <p style="text-align:center;font-size:18px;">
            Correct Answers: <b>${result.score}</b><br>
            Total Questions: <b>${result.total}</b>
          </p>
          <div class="score">
            Score: ${result.score} / ${result.total}
          </div>
        </div>
      </div>
    `;
  })
  .catch(err => {
    console.error("Submission failed:", err);
  });
}
