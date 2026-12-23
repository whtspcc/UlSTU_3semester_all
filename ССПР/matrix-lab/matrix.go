package matrix

import "errors"

// MinElement возвращает наименьший элемент матрицы.
func MinElement(m [][]float64) (float64, error) {
	found := false
	var minVal float64

	for _, row := range m {
		for _, v := range row {
			if !found || v < minVal {
				minVal = v
				found = true
			}
		}
	}

	if !found {
		return 0, errors.New("matrix has no elements")
	}
	return minVal, nil
}

// DivideByMin делит каждый элемент матрицы на наименьший элемент.
// Исходная матрица не меняется.
func DivideByMin(m [][]float64) ([][]float64, error) {
	minVal, err := MinElement(m)
	if err != nil {
		return nil, err
	}
	if minVal == 0 {
		return nil, errors.New("minimum element is zero, division impossible")
	}

	result := make([][]float64, len(m))
	for i, row := range m {
		result[i] = make([]float64, len(row))
		for j, v := range row {
			result[i][j] = v / minVal
		}
	}
	return result, nil
}
