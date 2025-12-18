class VirtualServo:
    """Симуляція повороту камери (кути 0-180 градусів)"""
    
    def __init__(self, name, initial_angle=90):
        self.name = name
        self.angle = initial_angle

    def update(self, delta):
        """Змінює кут на певне значення (delta)"""
        self.angle += delta
        self.angle = max(0, min(180, self.angle))
        return self.angle