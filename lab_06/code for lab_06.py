import numpy as np
import matplotlib.pyplot as plt
from scipy.integrate import solve_ivp


# ============================================================
# 1. ФИЗИЧЕСКИЕ ПАРАМЕТРЫ СИСТЕМЫ
# ============================================================

m = 25.0          # Масса платформы, кг
k = 4000.0        # Жесткость пружины, Н/м
c = 350.0         # Коэффициент демпфирования, Н*с/м

H_max = 0.08      # Максимальная высота неровности, м
t_bump = 0.4      # Продолжительность неровности, с

g = 9.81          # Ускорение свободного падения, м/с^2

t_start = 0.0
t_end = 3.0

initial_conditions = [0.0, 0.0]


# ============================================================
# 2. ФУНКЦИЯ ПРОФИЛЯ ДОРОЖНОЙ НЕРОВНОСТИ
# ============================================================

def road_profile(t):
    """
    Вычисляет высоту дорожной неровности h(t).

    До момента t_bump дорога имеет форму синусоидального
    выступа, после чего высота равна нулю.
    """
    if 0 <= t <= t_bump:
        return H_max * np.sin(np.pi * t / t_bump) ** 2

    return 0.0


def road_velocity(t):
    """
    Вычисляет производную профиля дороги dh/dt.
    """
    if 0 <= t <= t_bump:
        return (H_max * np.pi / t_bump *
                np.sin(2 * np.pi * t / t_bump))

    return 0.0


# ============================================================
# 3. МОДЕЛЬ ДИНАМИКИ ПОДВЕСКИ
# ============================================================

def suspension_dynamics(t, state):
    """
    Правая часть системы дифференциальных уравнений.

    state[0] - вертикальное перемещение корпуса z, м.
    state[1] - вертикальная скорость корпуса dz/dt, м/с.

    Возвращает:
    [dz/dt, d2z/dt2]
    """

    z, velocity = state

    h = road_profile(t)
    h_dot = road_velocity(t)

    # Уравнение вертикального ускорения
    acceleration = (
        -c * (velocity - h_dot)
        -k * (z - h)
    ) / m

    return [velocity, acceleration]


# ============================================================
# 4. ЧИСЛЕННОЕ РЕШЕНИЕ ДИФФЕРЕНЦИАЛЬНОГО УРАВНЕНИЯ
# ============================================================

def simulate_suspension():
    """
    Выполняет численное интегрирование системы ОДУ
    с помощью solve_ivp.
    """

    t_eval = np.linspace(t_start, t_end, 1000)

    solution = solve_ivp(
        suspension_dynamics,
        (t_start, t_end),
        initial_conditions,
        method='RK45',
        t_eval=t_eval,
        rtol=1e-9,
        atol=1e-11
    )

    if not solution.success:
        raise RuntimeError("Ошибка при решении системы ОДУ")

    return solution


# ============================================================
# 5. РАСЧЕТ ВЕРТИКАЛЬНОГО УСКОРЕНИЯ
# ============================================================

def calculate_acceleration(solution):
    """
    Вычисляет вертикальное ускорение корпуса
    в каждой временной точке.
    """

    acceleration = []

    for i, t in enumerate(solution.t):

        z = solution.y[0, i]
        velocity = solution.y[1, i]

        # Повторное вычисление правой части ОДУ
        acceleration_value = suspension_dynamics(
            t, [z, velocity]
        )[1]

        acceleration.append(acceleration_value)

    return np.array(acceleration)


# ============================================================
# 6. ВЫЧИСЛЕНИЕ ПОКАЗАТЕЛЕЙ СИСТЕМЫ
# ============================================================

def calculate_parameters(solution, acceleration):
    """
    Определяет максимальное ускорение и коэффициент
    динамичности подвески.
    """

    z = solution.y[0]

    # Максимальное абсолютное вертикальное ускорение
    max_acceleration = np.max(np.abs(acceleration))

    # Время достижения максимального ускорения
    max_acceleration_index = np.argmax(
        np.abs(acceleration)
    )

    max_acceleration_time = solution.t[
        max_acceleration_index
    ]

    # Максимальное перемещение корпуса
    max_displacement = np.max(z)

    # Коэффициент динамичности по отношению
    # максимального ускорения к ускорению свободного падения
    dynamic_coefficient = max_acceleration / g

    return (
        max_acceleration,
        max_acceleration_time,
        max_displacement,
        dynamic_coefficient
    )


# ============================================================
# 7. ВЫВОД РЕЗУЛЬТАТОВ
# ============================================================

def print_results(parameters):

    max_acc, max_acc_time, max_z, k_dyn = parameters

    print("=" * 55)
    print(" РЕЗУЛЬТАТЫ МОДЕЛИРОВАНИЯ ПНЕВМАТИЧЕСКОЙ ПОДВЕСКИ")
    print("=" * 55)

    print(f"Максимальное вертикальное ускорение: "
          f"{max_acc:.4f} м/с^2")

    print(f"Время максимального ускорения: "
          f"{max_acc_time:.4f} с")

    print(f"Максимальное перемещение корпуса: "
          f"{max_z:.4f} м")

    print(f"Коэффициент динамичности: "
          f"{k_dyn:.4f}")

    print("=" * 55)


# ============================================================
# 8. ПОСТРОЕНИЕ ГРАФИКОВ
# ============================================================

def plot_results(solution, acceleration):

    t = solution.t
    z = solution.y[0]

    # Вычисление профиля дороги
    h = np.array([road_profile(time) for time in t])

    # Создание двух графиков
    fig, axs = plt.subplots(2, 1, figsize=(11, 9))

    # Первый график: профиль дороги и перемещение корпуса
    axs[0].plot(
        t, h,
        'r--',
        linewidth=2,
        label='Профиль дорожной неровности h(t)'
    )

    axs[0].plot(
        t, z,
        'b-',
        linewidth=2,
        label='Перемещение корпуса z(t)'
    )

    axs[0].set_title(
        'Профиль дороги и вертикальное перемещение платформы'
    )
    axs[0].set_xlabel('Время t, с')
    axs[0].set_ylabel('Перемещение, м')
    axs[0].grid(True)
    axs[0].legend()

    # Второй график: вертикальное ускорение
    axs[1].plot(
        t, acceleration,
        'g-',
        linewidth=2,
        label='Вертикальное ускорение az(t)'
    )

    # Отметка максимального ускорения
    max_index = np.argmax(np.abs(acceleration))

    axs[1].scatter(
        t[max_index],
        acceleration[max_index],
        color='red',
        s=60,
        label='Максимальное ускорение'
    )

    axs[1].set_title(
        'Вертикальное ускорение корпуса платформы'
    )
    axs[1].set_xlabel('Время t, с')
    axs[1].set_ylabel('Ускорение, м/с²')
    axs[1].grid(True)
    axs[1].legend()

    plt.tight_layout()
    plt.show()


# ============================================================
# 9. ГЛАВНАЯ ФУНКЦИЯ ПРОГРАММЫ
# ============================================================

def main():

    # Шаг 1. Моделирование подвески
    solution = simulate_suspension()

    # Шаг 2. Вычисление ускорения
    acceleration = calculate_acceleration(solution)

    # Шаг 3. Расчет характеристик системы
    parameters = calculate_parameters(
        solution, acceleration
    )

    # Шаг 4. Вывод численных результатов
    print_results(parameters)

    # Шаг 5. Построение графиков
    plot_results(solution, acceleration)


# ============================================================
# 10. ЗАПУСК ПРОГРАММЫ
# ============================================================

if __name__ == "__main__":
    main()