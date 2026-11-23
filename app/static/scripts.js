// QUIZ DA MATÉRIA
document.addEventListener("DOMContentLoaded", () => {

    const perguntas = document.querySelectorAll(".quiz-pergunta");
    const botaoProxima = document.getElementById("quiz-proxima");
    const resultado = document.getElementById("quiz-resultado");
    const container = document.getElementById("quiz-container");

    if (!perguntas.length || !botaoProxima) return;

    let indiceAtual = 0;
    let pontuacao = 0;
    let respondeu = false;

    perguntas.forEach(pergunta => {

        const opcoes = pergunta.querySelectorAll(".quiz-opcao");
        const feedback = pergunta.querySelector(".quiz-feedback");
        const correta = pergunta.dataset.correta;

        opcoes.forEach(botao => {

            botao.addEventListener("click", () => {

                if (respondeu) return;

                respondeu = true;

                const escolha = botao.dataset.letra;

                if (escolha === correta) {
                    pontuacao++;

                    feedback.innerHTML = `
                        <div class="alert alert-success">
                            Você acertou!
                        </div>
                    `;
                } else {
                    feedback.innerHTML = `
                        <div class="alert alert-danger">
                            Você errou! A alternativa correta era ${correta}.
                        </div>
                    `;
                }

                opcoes.forEach(opcao => {
                    opcao.disabled = true;
                });

                botaoProxima.disabled = false;

                if (indiceAtual === perguntas.length - 1) {
                    botaoProxima.textContent = "Ver resultado";
                }

            });

        });

    });

    botaoProxima.addEventListener("click", () => {

        if (!respondeu) return;

        perguntas[indiceAtual].hidden = true;
        indiceAtual++;
        respondeu = false;

        if (indiceAtual < perguntas.length) {

            perguntas[indiceAtual].hidden = false;
            botaoProxima.disabled = true;

            botaoProxima.textContent =
                indiceAtual === perguntas.length - 1
                ? "Ver resultado"
                : "Próxima pergunta";

        } else {

            container.hidden = true;
            botaoProxima.hidden = true;
            resultado.hidden = false;

            resultado.innerHTML = `
                <h3>Quiz concluído!</h3>

                <p class="fs-5">
                    Você acertou ${pontuacao} de ${perguntas.length} perguntas.
                </p>

                <p>
                    ${
                        pontuacao === 3
                        ? "Parabéns! Você acertou todas!"
                        : pontuacao === 2
                        ? "Muito bem! Você conhece bastante sobre o assunto!"
                        : pontuacao === 1
                        ? "Bom começo! Continue explorando a matéria."
                        : "Que tal revisar a matéria e tentar novamente?"
                    }
                </p>

                <button class="btn btn-success mt-2"
                        onclick="location.reload()">
                    Refazer quiz
                </button>
            `;
        }

    });

});