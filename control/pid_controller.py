import time

class PIDController:
    """PID-регулятор для плавного стеження за об'єктом"""
    
    def __init__(self, kp, ki, kd):
        self.kp = kp  
        self.ki = ki  
        self.kd = kd  
        
        self.prev_error = 0
        self.integral = 0
        self.last_time = time.time()

    def compute(self, error):
        """Обчислює вихідне значення на основі помилки (відстань до центру)"""
        now = time.time()
        dt = now - self.last_time
        if dt <= 0: dt = 0.001
        
        p_term = self.kp * error
        
        self.integral += error * dt
        i_term = self.ki * self.integral
        
        derivative = (error - self.prev_error) / dt
        d_term = self.kd * derivative
        
        self.prev_error = error
        self.last_time = now
        
        return p_term + i_term + d_term

    def reset(self):
        self.prev_error = 0
        self.integral = 0