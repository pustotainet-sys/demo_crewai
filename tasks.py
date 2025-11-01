"""
Определение задач для системы распределения
"""
from crewai import Task
from typing import List, Dict, Union


def create_analysis_task(agent, unassigned_tasks: List[Dict]) -> Task:
    """
    Задача для Task Analyzer - анализ неназначенных задач
    """
    tasks_description = "\n".join([
        f"- Задача #{task['id']}: {task['title']} (Описание: {task['description']})"
        for task in unassigned_tasks
    ])

    return Task(
        description=f"""Проанализируйте следующие неназначенные задачи:

{tasks_description}

Для каждой задачи определите:
1. Приоритет (высокий/средний/низкий)
2. Сложность (1-10)
3. Требуемые навыки
4. Ориентировочное время выполнения

Представьте анализ в структурированном виде.""",
        agent=agent,
        expected_output="Детальный анализ каждой задачи с указанием приоритета, сложности, требуемых навыков и времени выполнения",
        context=[]
    )


def create_team_analysis_task(agent, team_members: List[Dict], task_analysis: Union[str, Task]) -> Task:
    """
    Задача для Team Analyzer - анализ команды
    """
    team_description = "\n".join([
        f"- {member['name']}: навыки - {', '.join(member['skills'])}, текущая загруженность - {member['workload']}%"
        for member in team_members
    ])

    # Определяем контекст в зависимости от типа task_analysis
    context_tasks = [task_analysis] if isinstance(task_analysis, Task) else []

    return Task(
        description=f"""На основе анализа задач оцените возможности команды:

Команда:
{team_description}

Используйте результат предыдущего анализа задач для определения:
1. Кто из членов команды может выполнить каждую задачу
2. Текущую загруженность каждого члена команды
3. Рекомендации по распределению с учетом навыков и загруженности

Представьте рекомендации в структурированном виде.""",
        agent=agent,
        expected_output="Анализ возможностей команды с рекомендациями по распределению задач",
        context=context_tasks
    )


def create_distribution_task(agent, task_analysis: Union[str, Task], team_analysis: Union[str, Task]) -> Task:
    """
    Задача для Task Distributor - распределение задач
    """
    # Определяем контекст на основе переданных задач
    context_tasks = []
    if isinstance(task_analysis, Task):
        context_tasks.append(task_analysis)
    if isinstance(team_analysis, Task):
        context_tasks.append(team_analysis)

    return Task(
        description=f"""На основе анализа задач и команды примите финальное решение о распределении:

Используйте результаты предыдущих анализов для создания финального плана:
1. Назначьте каждую задачу конкретному члену команды
2. Укажите обоснование для каждого назначения
3. Убедитесь в балансе нагрузки
4. Учтите приоритеты и сроки

Представьте финальный план в структурированном виде.""",
        agent=agent,
        expected_output="Финальный план распределения задач с обоснованием каждого назначения",
        context=context_tasks
    )
