import pandas as pd
import matplotlib.pyplot as plt
import numpy as np 

from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import precision_score
from sklearn.preprocessing import StandardScaler
from sklearn.preprocessing import LabelEncoder


# 1. загрузка и анализ датасета

def load_data():
    url = "https://raw.githubusercontent.com/uiuc-cse/data-fa14/gh-pages/data/iris.csv"

    data = pd.read_csv(url)

    return data


def analyze_data(data):
    features = [
        "sepal_length",
        "sepal_width",
        "petal_length",
        "petal_width"
    ]

    print(data.info())

    # 1a. признаки объекта
    print("\nПРИЗНАКИ ОБЪЕКТА:")

    for feature in features:
        print(feature)

    print("\nМетка класса: species")

    # 1b. баланс датасета
    print("\nБАЛАНС ДАТАСЕТА:")

    class_counts = data["species"].value_counts()

    print(class_counts)

    # 1c. как метки разделяют объекты
    print("\nСРЕДНИЕ ЗНАЧЕНИЯ ПРИЗНАКОВ ДЛЯ КАЖДОГО КЛАССА:")

    class_means = data.groupby("species")[features].mean()

    print(class_means)

    print("\nМИНИМАЛЬНЫЕ ЗНАЧЕНИЯ:")

    class_min = data.groupby("species")[features].min()

    print(class_min)

    print("\nМАКСИМАЛЬНЫЕ ЗНАЧЕНИЯ:")

    class_max = data.groupby("species")[features].max()

    print(class_max)

    return features


# 2.ручная классификация

def manual_predict(row):

    if row["petal_length"] < 2.0:
        return "setosa"

    elif row["petal_length"] < 5.0 and row["petal_width"] < 1.8:
        return "versicolor"

    else:
        return "virginica"


def manual_classification(data):

    print("2. РУЧНАЯ КЛАССИФИКАЦИЯ")

    data["manual_prediction"] = data.apply(
        manual_predict,
        axis=1
    )

    print("\nРЕЗУЛЬТАТЫ КЛАССИФИКАЦИИ:")

    print(
        data[
            [
                "sepal_length",
                "sepal_width",
                "petal_length",
                "petal_width",
                "species",
                "manual_prediction"
            ]
        ]
    )

    correct = (
        data["species"] == data["manual_prediction"]
    ).sum()

    total = len(data)

    accuracy = correct / total

    print("\nТОЧНОСТЬ РУЧНОЙ КЛАССИФИКАЦИИ:")

    print(f"Правильных прогнозов: {correct}")
    print(f"Всего объектов: {total}")
    print(f"Accuracy: {accuracy:.2%}")

    data.to_csv(
        "manual_prediction.csv",
        index=False
    )

    print("\nРезультаты сохранены в manual_prediction.csv")

# 3. дерево решений

def decision_tree(data, features):

    print("3. ДЕРЕВО РЕШЕНИЙ")

    X = data[features]
    y = data["species"]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.8,
        random_state=42,
        stratify=y
    )

    depths = [3, 5, 7, 10]

    results = []

    for depth in depths:

        model = DecisionTreeClassifier(
            max_depth=depth,
            random_state=42
        )

        model.fit(
            X_train,
            y_train
        )

        predictions = model.predict(X_test)

        accuracy = (
            predictions == y_test
        ).mean()

        precision = precision_score(
            y_test,
            predictions,
            average="weighted"
        )

        results.append({
            "max_depth": depth,
            "accuracy": accuracy,
            "precision": precision
        })

        print(f"\nГлубина дерева: {depth}")
        print(f"Accuracy: {accuracy:.2%}")
        print(f"Precision: {precision:.2%}")

    results_df = pd.DataFrame(results)

    print("\nРЕЗУЛЬТАТЫ ВСЕХ МОДЕЛЕЙ:")

    print(results_df)

    results_df.to_csv(
        "decision_tree_results.csv",
        index=False
    )

    # лучшая модель
    best_model = DecisionTreeClassifier(
        max_depth=3,
        random_state=42
    )

    best_model.fit(
        X_train,
        y_train
    )

    best_predictions = best_model.predict(X_test)

    tree_predictions_df = X_test.copy()

    tree_predictions_df["real_species"] = y_test
    tree_predictions_df["tree_prediction"] = best_predictions

    print("\nПРОГНОЗЫ ЛУЧШЕЙ МОДЕЛИ:")

    print(tree_predictions_df)

    tree_predictions_df.to_csv(
        "decision_tree_predictions.csv",
        index=False
    )

    print("\nРезультаты сохранены:")
    print("decision_tree_results.csv")
    print("decision_tree_predictions.csv")

# 4. линейная модель

def prepare_linear_data(data, features):

    X = data[features]
    y = data["species"]

    # стандартизация признаков
    scaler = StandardScaler()

    X_scaled = scaler.fit_transform(X)

    # преобразование названий классов в числа
    encoder = LabelEncoder()

    y_encoded = encoder.fit_transform(y)

    # разделение данных
    X_train, X_test, y_train, y_test = train_test_split(
        X_scaled,
        y_encoded,
        test_size=0.8,
        random_state=42,
        stratify=y_encoded
    )

    return (
        X_train,
        X_test,
        y_train,
        y_test
    )

def softmax(z):

    exp_z = np.exp(
        z - np.max(
            z,
            axis=1,
            keepdims=True
        )
    )

    return exp_z / np.sum(
        exp_z,
        axis=1,
        keepdims=True
    )

def train_softmax(
    X_train,
    y_train,
    iterations,
    learning_rate=0.1
):

    n_samples = X_train.shape[0] # how much flowers in x_train
    n_features = X_train.shape[1] # how much species
    n_classes = len(np.unique(y_train)) # how much classes

    weights = np.zeros(
        (n_features, n_classes)
    )

    bias = np.zeros(
        n_classes
    )

    losses = []
    weight_norms = []
    update_norms = []

    for iteration in range(iterations):

        # Получаем оценки классов
        scores = X_train @ weights + bias

        # Преобразуем оценки в вероятности
        probabilities = softmax(scores)

        # One-hot представление правильных классов
        one_hot = np.zeros_like(
            probabilities
        )

        one_hot[
            np.arange(n_samples),
            y_train
        ] = 1

        # Ошибка
        error = probabilities - one_hot

        # Градиент весов
        gradient_weights = (
            X_train.T @ error
        ) / n_samples

        # Градиент смещения
        gradient_bias = np.mean(
            error,
            axis=0
        )

        # Сохраняем старые веса
        old_weights = weights.copy()

        # Обновляем веса
        weights -= (
            learning_rate *
            gradient_weights
        )

        # Обновляем bias
        bias -= (
            learning_rate *
            gradient_bias
        )

        # Функция потерь
        loss = -np.mean(
            np.log(
                probabilities[
                    np.arange(n_samples),
                    y_train
                ] + 1e-15
            )
        )

        losses.append(loss)

        # L2-норма весов
        weight_norm = np.linalg.norm(
            weights
        )

        weight_norms.append(
            weight_norm
        )

        # L2-норма изменения весов
        update_norm = np.linalg.norm(
            weights - old_weights
        )

        update_norms.append(
            update_norm
        )

    return (
        weights,
        bias,
        losses,
        weight_norms,
        update_norms
    )


def linear_model(data, features):

    print("4. ЛИНЕЙНАЯ МОДЕЛЬ")

    (
        X_train,
        X_test,
        y_train,
        y_test
    ) = prepare_linear_data(
        data,
        features
    )

    print("\nДанные для линейной модели:")

    print(
        "Размер обучающей выборки:",
        X_train.shape
    )

    print(
        "Размер тестовой выборки:",
        X_test.shape
    )

    print("\nЗакодированные классы:")

    print(
        np.unique(y_train)
    )

    iterations_list = list(
        range(10, 101, 10)
    )

    linear_results = []

    for iterations in iterations_list:

        (
            weights,
            bias,
            losses,
            weight_norms,
            update_norms
        ) = train_softmax(
            X_train,
            y_train,
            iterations=iterations,
            learning_rate=0.1
        )

        # Прогноз
        test_scores = (
            X_test @ weights + bias
        )

        test_probabilities = softmax(
            test_scores
        )

        linear_predictions = np.argmax(
            test_probabilities,
            axis=1
        )

        # Accuracy
        accuracy = (
            linear_predictions == y_test
        ).mean()

        # Precision
        precision = precision_score(
            y_test, 
            linear_predictions,
            average="weighted",
            zero_division=0
        )

        linear_results.append({
            "iterations": iterations,
            "loss": losses[-1],
            "accuracy": accuracy,
            "precision": precision,
            "weight_norm": weight_norms[-1],
            "update_norm": update_norms[-1]
        })

        print(
            f"\nКоличество итераций: {iterations}"
        )

        print(
            f"Loss: {losses[-1]:.6f}"
        )

        print(
            f"Accuracy: {accuracy:.2%}"
        )

        print(
            f"Precision: {precision:.2%}"
        )

        print(
            f"L2-норма весов: "
            f"{weight_norms[-1]:.6f}"
        )

        print(
            f"L2-норма изменения весов: "
            f"{update_norms[-1]:.6f}"
        )

    linear_results_df = pd.DataFrame(
        linear_results
    )

    print("\nРЕЗУЛЬТАТЫ ЛИНЕЙНОЙ МОДЕЛИ:")

    print(
        linear_results_df
    )

    linear_results_df.to_csv(
        "linear_model_results.csv",
        index=False
    )

    print(
        "\nРезультаты сохранены в "
        "linear_model_results.csv"
    )

    return linear_results_df


# 5. графики

def plot_graphs(linear_results_df):

    print("5. ГРАФИКИ")

    # 5a. Loss

    plt.figure()

    plt.plot(
        linear_results_df["iterations"],
        linear_results_df["loss"],
        marker="o"
    )

    plt.xlabel(
        "Количество итераций"
    )

    plt.ylabel(
        "Loss"
    )

    plt.title(
        "Изменение функции потерь"
    )

    plt.grid()

    plt.show()

    # 5b. Accuracy и Precision

    plt.figure()

    plt.plot(
        linear_results_df["iterations"],
        linear_results_df["accuracy"],
        marker="o",
        label="Accuracy"
    )

    plt.plot(
        linear_results_df["iterations"],
        linear_results_df["precision"],
        marker="o",
        label="Precision"
    )

    plt.xlabel(
        "Количество итераций"
    )

    plt.ylabel(
        "Значение метрики"
    )

    plt.title(
        "Accuracy и Precision линейной модели"
    )

    plt.legend()

    plt.grid()

    plt.show()

    # 5c. L2-норма весов

    plt.figure()

    plt.plot(
        linear_results_df["iterations"],
        linear_results_df["weight_norm"],
        marker="o"
    )

    plt.xlabel(
        "Количество итераций"
    )

    plt.ylabel(
        "L2-норма весов"
    )

    plt.title(
        "Изменение L2-нормы вектора весов"
    )

    plt.grid()

    plt.show()

    # 5d. L2-норма изменения весов

    plt.figure()

    plt.plot(
        linear_results_df["iterations"],
        linear_results_df["update_norm"],
        marker="o"
    )

    plt.xlabel(
        "Количество итераций"
    )

    plt.ylabel(
        "L2-норма изменения весов"
    )

    plt.title(
        "Изменение L2-нормы изменения весов"
    )

    plt.grid()

    plt.show()


# ОСНОВНАЯ ПРОГРАММА

def main():

    # Загрузка датасета
    data = load_data()

    # 1. Анализ датасета
    features = analyze_data(data)

    # 2. Ручная классификация
    manual_classification(data)

    # 3. Дерево решений
    decision_tree(data, features)

    # 4. Линейная модель
    linear_results_df = linear_model(
        data,
        features
    )

    # 5. Графики
    plot_graphs(
        linear_results_df
    )


if __name__ == "__main__":
    main()