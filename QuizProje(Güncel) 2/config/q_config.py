Q_CLUSTER = {
    'name': 'QuizPro_Task_Queue',    'workers': 4,
    'recycle': 500,
    'timeout': 600,
    'compress': True,
    'save_limit': 250,
    'queue_limit': 500,
    'cpu_affinity': 1,
    'orm': 'default'
}
