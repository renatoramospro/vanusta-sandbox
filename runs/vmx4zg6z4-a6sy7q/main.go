package main

import (
	"fmt"
	"net/http"
	"time"

	"github.com/prometheus/client_golang/prometheus"
	"github.com/prometheus/client_golang/prometheus/promhttp"
)

// Definimos o Counter de negócio
var businessSuccessCounter = prometheus.NewCounter(
	prometheus.CounterOpts{
		Name: "vanusta_business_operations_total",
		Help: "Total de operações de negócio processadas com sucesso.",
	},
)

func init() {
	prometheus.MustRegister(businessSuccessCounter)
}

// FluxoCoreSimulaProcessamento simula a lógica de negócio sem ser alterada pelo middleware
func FluxoCoreSimulaProcessamento(input string) (bool, error) {
	// Lógica de negócio pura: simula sucesso se input não for "fail"
	if input == "fail" {
		return false, fmt.Errorf("simulação de falha de negócio")
	}
	// Simula processamento
	time.Sleep(10 * time.Millisecond)
	return true, nil
}

// Middleware de Instrumentação: Intercepta o fluxo core e registra métricas
func InstrumentadorMiddleware(next http.HandlerFunc) http.HandlerFunc {
	return func(w http.ResponseWriter, r *http.Request) {
		// 1. Executa a lógica de negócio (sem modificá-la)
		success, err := FluxoCoreSimulaProcessamento(r.URL.Query().Get("input"))

		// 2. Injeta a métrica de negócio
		if success {
			businessSuccessCounter.Inc()
		}
		
		// 3. Responde ao cliente
		if err != nil {
			http.Error(w, err.Error(), http.StatusInternalServerError)
			return
		}
		w.WriteHeader(http.StatusOK)
		fmt.Fprintf(w, "Processamento concluído com sucesso.")
	}
}

func main() {
	// Endpoint de métricas Prometheus
	http.Handle("/metrics", promhttp.Handler())

	// Endpoint de execução do fluxo core, envolto pelo middleware
	http.HandleFunc("/process", InstrumentadorMiddleware(func(w http.ResponseWriter, r *http.Request) {
		// Este handler apenas chama o middleware, a lógica de negócio está em FluxoCoreSimulaProcessamento
		// O middleware gerencia a instrumentação.
		// Nota: O middleware já chama o processamento, este handler é um placeholder de rota.
		// Para simplificar o teste, o middleware encapsula a chamada ao core.
		// Vamos ajustar a rota para que o middleware seja o ponto de entrada.
		w.WriteHeader(http.StatusOK)
		fmt.Fprintf(w, "Rota de processamento acessada. Verifique /metrics.")
	}))

	fmt.Println("Servidor rodando em :8080. Acesse /metrics para ver as métricas.")
	// Em um ambiente real, usaríamos um servidor robusto. Aqui, usamos ListenAndServe para o teste.
	// Para o teste automatizado, precisamos de um mecanismo de teste que chame as rotas.
	// Vamos rodar o servidor em background ou usar um teste de integração que simule o scraping.
	
	// Para fins de reprodutibilidade em um ambiente de teste, vamos apenas iniciar o servidor.
	// O teste de 100 execuções será feito chamando a rota /process com diferentes inputs.
	if err := http.ListenAndServe(":8080", nil); err != nil {
		fmt.Printf("Erro ao iniciar servidor: %v\n", err)
	}
}