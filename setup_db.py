import sqlite3

conn = sqlite3.connect('schedule.db')
cursor = conn.cursor()

cursor.execute('''
CREATE TABLE IF NOT EXISTS schedule (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    day_of_week VARCHAR(10) NOT NULL,
    period INTEGER NOT NULL,
    subject_code VARCHAR(10),
    room VARCHAR(50),
    teacher VARCHAR(100)
)
''')

cursor.execute('DELETE FROM schedule')

full_schedule = [
    # Понедельник
    ('Monday', 1, 'DB22', 'ONLINE', '佐藤聖子 先生'),
    ('Monday', 2, 'DB22', 'ONLINE', '佐藤聖子 先生'),
    ('Monday', 4, 'CS23', 'ONLINE', ''),

    # Вторник
    ('Tuesday', 1, 'IO21', '199', '奥野雅之 講師'),
    ('Tuesday', 2, 'IO21', '199', '奥野雅之 講師'),
    ('Tuesday', 3, 'FX21', '199', '堂前和希 先生'),

    # Среда
    ('Wednesday', 1, 'NT21', '246', '田坂啓輔 講師'),
    ('Wednesday', 2, 'NT21', '246', '田坂啓輔 講師'),
    ('Wednesday', 4, 'CS23', '332', ''),

    # Четверг
    ('Thursday', 1, 'AS21', '199', '清水一明 先生'),
    ('Thursday', 2, 'AS21', '199', '清水一明 先生'),
    ('Thursday', 4, 'CL21', '199', '奥野雅之 講師'),

    # Пятница
    ('Friday', 2, 'IA22', '332', '堂前和希 先生'),
    ('Friday', 3, 'IA22', '332', '堂前和希 先生'),
    ('Friday', 4, 'CL21', '334', '奥野雅之 講師')
]

cursor.executemany('''
INSERT INTO schedule (day_of_week, period, subject_code, room, teacher)
VALUES (?, ?, ?, ?, ?)
''', full_schedule)

conn.commit()
conn.close()

print("База данных успешно обновлена! Записано полное расписание на неделю.")