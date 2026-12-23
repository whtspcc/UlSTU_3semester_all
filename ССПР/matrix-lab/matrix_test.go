package matrix

import (
	"reflect"
	"testing"
)

func TestDivideByMin(t *testing.T) {
	tests := []struct {
		name    string
		input   [][]float64
		want    [][]float64
		wantErr bool
	}{
		{"empty", [][]float64{}, nil, true},
		{"regular", [][]float64{{2, 4}, {6, 8}}, [][]float64{{1, 2}, {3, 4}}, false},
		{"min is zero", [][]float64{{0, 1}, {2, 3}}, nil, true},
		{"negatives", [][]float64{{-2, 4}}, [][]float64{{1, -2}}, false},
		{"ragged", [][]float64{{1, 2, 3}, {4}}, [][]float64{{1, 2, 3}, {4}}, false},
	}

	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			got, err := DivideByMin(tt.input)

			if (err != nil) != tt.wantErr {
				t.Fatalf("error = %v, wantErr %v", err, tt.wantErr)
			}
			if !tt.wantErr && !reflect.DeepEqual(got, tt.want) {
				t.Errorf("got %v, want %v", got, tt.want)
			}
		})
	}
}
