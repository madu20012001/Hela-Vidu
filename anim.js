const questionElement = document.getElementById('question');
const answerButtonsElement = document.getElementById('answer-buttons');
const nextButton = document.getElementById('next-btn');

let currentQuestionIndex = 0;

// ප්‍රශ්න ඇතුළත් Array එක
const questions = [
    {
        question: 'ලංකාවේ අගනුවර කුමක්ද?',
        answers: [
            { text: 'කොළඹ', correct: false },
            { text: 'ශ්‍රී ජයවර්ධනපුර කෝට්ටේ', correct: true },
            { text: 'මහනුවර', correct: false },
            { text: 'ගාල්ල', correct: false }
        ]
    },
    {
        question: 'HTML යන්නෙහි තේරුම කුමක්ද?',
        answers: [
            { text: 'Hyper Text Markup Language', correct: true },
            { text: 'High Tech Modern Language', correct: false },
            { text: 'Hyper Tabular Main Line', correct: false },
            { text: 'Home Tool Markup Language', correct: false }
        ]
    }
];

function startQuiz() {
    currentQuestionIndex = 0;
    showQuestion(questions[currentQuestionIndex]);
}

function showQuestion(question) {
    questionElement.innerText = question.question;
    answerButtonsElement.innerHTML = ''; // පරණ buttons අයින් කරනවා
    
    question.answers.forEach(answer => {
        const button = document.createElement('button');
        button.innerText = answer.text;
        button.classList.add('btn');
        button.addEventListener('click', () => selectAnswer(answer));
        answerButtonsElement.appendChild(button);
    });
}

function selectAnswer(answer) {
    if (answer.correct) {
        alert("නිවැරදියි! 🎉");
    } else {
        alert("වැරදියි, නැවත උත්සාහ කරන්න. ❌");
    }
    
    // ඊළඟ ප්‍රශ්නයට යන්න Button එක පෙන්වනවා
    nextButton.classList.remove('hide');
}

nextButton.addEventListener('click', () => {
    currentQuestionIndex++;
    if (currentQuestionIndex < questions.length) {
        showQuestion(questions[currentQuestionIndex]);
        nextButton.classList.add('hide');
    } else {
        alert("Quiz එක ඉවරයි! සුපිරි.");
        startQuiz();
    }
});

startQuiz();