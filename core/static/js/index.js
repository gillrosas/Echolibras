const texto = document.querySelector("#texto-traduzido");
const btnStart = document.querySelector("#btnStart");
const btnStop = document.querySelector("#btnStop");

window.SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
const recognition = new SpeechRecognition();
recognition.interimResults = true;
recognition.lang = "pt-BR";

let p = document.createElement("p");
let isListening = false;

recognition.addEventListener("result", (e) => {
    const text = Array.from(e.results)
        .map((result) => result[0])
        .map((result) => result.transcript)
        .join("");

    if (e.results[0].isFinal) {
        texto.innerHTML = "";
        p.innerText = text;
        texto.appendChild(p);

        const vlibras = window.VLibras || null;
        if (vlibras && vlibras.update) {
            vlibras.update();
        }

        salvarTraducaoNoBanco(text);
        p.click();
        p = document.createElement("p");
    }
});

recognition.addEventListener("end", () => {
    if (isListening) {
        recognition.start();
    }
});

btnStart.addEventListener("click", () => {
    if (!isListening) {
        recognition.start();
        isListening = true;
    }
});

btnStop.addEventListener("click", () => {
    if (isListening) {
        isListening = false;
        recognition.stop();
    }
});
function salvarTraducaoNoBanco(texto) {
    fetch('/salvar-traducao/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/x-www-form-urlencoded',
            'X-CSRFToken': getCookie('csrftoken')  // importante para segurança
        },
        body: new URLSearchParams({
            'texto': texto
        })
    })
    .then(response => response.json())
    .then(data => {
        if(data.status === 'sucesso'){
            console.log('Tradução salva no banco!');
        } else {
            console.error('Erro ao salvar tradução:', data.mensagem);
        }
    })
    .catch(error => console.error('Erro na requisição:', error));
}

// Função para pegar o cookie CSRF do Django (essencial para POSTs seguros)
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let cookie of cookies) {
            cookie = cookie.trim();
            if (cookie.startsWith(name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}