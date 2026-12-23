package main

import (
	"encoding/json"
	"flag"
	"fmt"
	"log"
	"net"

	"matrix-lab"
)

// Request — запрос от клиента.
type Request struct {
	Matrix [][]float64 `json:"matrix"`
}

// Response — ответ сервера.
type Response struct {
	Result [][]float64
	Min    float64 `json:"min"`
	Error  string  `json:"error,omitempty"`
}

func main() {
	addr := flag.String("addr", ":9000", "адрес для прослушивания")
	flag.Parse()

	ln, err := net.Listen("tcp", *addr)
	if err != nil {
		log.Fatal(err)
	}
	defer ln.Close()
	fmt.Println("сервер запущен на", *addr)

	for {
		conn, err := ln.Accept()
		if err != nil {
			log.Println("accept:", err)
			continue
		}
		go handle(conn)
	}
}

func handle(conn net.Conn) {
	defer conn.Close()

	var req Request
	if err := json.NewDecoder(conn).Decode(&req); err != nil {
		json.NewEncoder(conn).Encode(Response{Error: "неверный запрос: " + err.Error()})
		return
	}
	fmt.Println("получена матрица:", req.Matrix)

	var resp Response
	minVal, err := matrix.MinElement(req.Matrix)
	if err != nil {
		resp.Error = err.Error()
	} else {
		resp.Min = minVal
		result, err := matrix.DivideByMin(req.Matrix)
		if err != nil {
			resp.Error = err.Error()
		} else {
			resp.Result = result
		}
	}

	fmt.Println("ответ:", resp)
	json.NewEncoder(conn).Encode(resp)
}
