
import logging
logging.getLogger('crewai').setLevel(logging.ERROR)
logging.getLogger('openai').setLevel(logging.ERROR)
logging.getLogger('root').setLevel(logging.ERROR)

from crewai import Crew, Process
from agents import create_task_analyzer, create_team_analyzer, create_task_distributor
from tasks import create_analysis_task, create_team_analysis_task, create_distribution_task


# Демо-данные: неназначенные задачи
UNASSIGNED_TASKS = [
    {
        "id": 1,
        "title": "Разработка API для аутентификации",
        "description": "Необходимо создать REST API для системы аутентификации пользователей"
    },
    {
        "id": 2,
        "title": "Дизайн главной страницы",
        "description": "Создать макет главной страницы в Figma"
    },
    {
        "id": 3,
        "title": "Настройка CI/CD pipeline",
        "description": "Настроить автоматическое тестирование и деплой"
    },
    {
        "id": 4,
        "title": "Написание unit-тестов",
        "description": "Покрыть тестами модуль обработки платежей"
    }
]

# Демо-данные: члены команды
TEAM_MEMBERS = [
    {
        "name": "Алексей",
        "skills": ["Python", "FastAPI", "PostgreSQL", "Docker"],
        "workload": 60
    },
    {
        "name": "Мария",
        "skills": ["UI/UX", "Figma", "React", "CSS"],
        "workload": 40
    },
    {
        "name": "Дмитрий",
        "skills": ["DevOps", "CI/CD", "Kubernetes", "AWS"],
        "workload": 50
    },
    {
        "name": "Елена",
        "skills": ["Python", "Testing", "Pytest", "QA"],
        "workload": 30
    }
]


def run_demo():
    """
    Запуск демонстрации мультиагентной системы
    """
    print("=" * 80)
    print("ДЕМОНСТРАЦИЯ МУЛЬТИАГЕНТНОЙ СИСТЕМЫ РАСПРЕДЕЛЕНИЯ ЗАДАЧ")
    print("=" * 80)
    print("\nИсходные данные:")
    print(f"\nНеназначенные задачи ({len(UNASSIGNED_TASKS)}):")
    for task in UNASSIGNED_TASKS:
        print(f"  - [{task['id']}] {task['title']}")

    print(f"\nЧлены команды ({len(TEAM_MEMBERS)}):")
    for member in TEAM_MEMBERS:
        print(f"  - {member['name']}: {', '.join(member['skills'])} (загруженность: {member['workload']}%)")

    print("\n" + "=" * 80)
    print("ЗАПУСК МУЛЬТИАГЕНТНОЙ СИСТЕМЫ")
    print("=" * 80 + "\n")

    # Создание агентов
    print("Создание агентов...")
    task_analyzer = create_task_analyzer()
    team_analyzer = create_team_analyzer()
    task_distributor = create_task_distributor()
    print("[OK] Агенты созданы\n")

    # Создание задач для агентов
    print("Создание задач для агентов...")

    # Задача 1: Анализ задач (для Task Analyzer)
    analysis_task = create_analysis_task(task_analyzer, UNASSIGNED_TASKS)

    # Задача 2: Анализ команды (для Team Analyzer)
    # Получит результат предыдущей задачи через context
    team_task = create_team_analysis_task(
        team_analyzer,
        TEAM_MEMBERS,
        analysis_task  # Передаем задачу для использования в context
    )

    # Задача 3: Распределение задач (для Task Distributor)
    distribution_task = create_distribution_task(
        task_distributor,
        analysis_task,  # Результат задачи 1
        team_task       # Результат задачи 2
    )

    print("[OK] Задачи созданы\n")

    # Создание Crew
    print("Создание команды агентов (Crew)...")
    crew = Crew(
        agents=[task_analyzer, team_analyzer, task_distributor],
        tasks=[analysis_task, team_task, distribution_task],
        process=Process.sequential,  # Последовательное выполнение задач
        verbose=True
        # manager_llm не требуется для sequential процесса
    )
    print("[OK] Crew создана\n")

    # Запуск процесса
    print("=" * 80)
    print("НАЧАЛО РАБОТЫ АГЕНТОВ")
    print("=" * 80 + "\n")

    try:
        result = crew.kickoff()
        
        print("\n" + "=" * 80)
        print("РЕЗУЛЬТАТ РАБОТЫ СИСТЕМЫ")
        print("=" * 80)
        print(result)
        print("=" * 80)

    except Exception as e:
        print("Ошибка при выполнении мультиагентной системы:")
        print(f"  {type(e).__name__}: {e}")

if __name__ == "__main__":
    run_demo()
