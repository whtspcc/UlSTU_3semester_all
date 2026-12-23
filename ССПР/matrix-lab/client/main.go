package main

import (
	"encoding/json"
	"flag"
	"fmt"
	"log"
	"net"
	"os"
	"strconv"
	"strings"
)

// Request — запрос серверу.
type Request struct {
	Matrix [][]float64 `json:"matrix"`
}

// Response — ответ сервера.
type Response struct {
	Result [][]float64 `json:"result,omitempty"`
	Min    float64     `json:"min"`
	Error  string      `json:"error,omitempty"`
}

// parseMatrix разбирает строку вида "1 2; 3 4".
// Строки разделяются точкой с запятой, числа — пробелами или запятыми.
func parseMatrix(s string) ([][]float64, error) {
	var m [][]float64
	for _, rowStr := range strings.Split(s, ";") {
		var row []float64
		for _, f := range strings.Fields(strings.ReplaceAll(rowStr, ",", " ")) {
			v, err := strconv.ParseFloat(f, 64)
			if err != nil {
				return nil, fmt.Errorf("неверное число %q: %w", f, err)
			}
			row = append(row, v)
		}
		if len(row) > 0 {
			m = append(m, row)
		}
	}
	return m, nil
}

func main() {
	addr := flag.String("addr", "localhost:9000", "адрес сервера")
	data := flag.String("m", "", `матрица, например "2 4; 6 8"`)
	flag.Parse()

	if *data == "" {
		fmt.Println("использование: client -addr localhost:9000 -m \"2 4; 6 8\"")
		os.Exit(1)
	}

	matrix, err := parseMatrix(*data)
	if err != nil {
		log.Fatal(err)
	}

	conn, err := net.Dial("tcp", *addr)
	if err != nil {
		log.Fatal("не удалось подключиться к серверу: ", err)
	}
	defer conn.Close()

	if err := json.NewEncoder(conn).Encode(Request{Matrix: matrix}); err != nil {
		log.Fatal("отправка запроса: ", err)
	}

	var resp Response
	if err := json.NewDecoder(conn).Decode(&resp); err != nil {
		log.Fatal("чтение ответа: ", err)
	}

	if resp.Error != "" {
		fmt.Println("ошибка сервера:", resp.Error)
		return
	}
	fmt.Println("наименьший элемент:", resp.Min)
	fmt.Println("результат:")
	for _, row := range resp.Result {
		fmt.Println(row)
	}
}
