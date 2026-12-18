# Modelo de uso do momento. Curtos; dependem so das imagens da familia.
.PHONY: subir baixar restaurar-momento conferir-momento

subir:
	docker compose up -d

baixar:
	docker compose down

# Volta ao momento congelado (pede confirmacao; SIM=1 pula).
restaurar-momento:
	@./restaurar.sh

# Confere que cada tabela bate, byte a byte, com o momento.
conferir-momento:
	@./conferir.sh
