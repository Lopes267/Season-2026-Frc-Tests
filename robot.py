import wpilib 
import phoenix6

class Robot(wpilib.TimedRobot):
    def robotInit(self):
       self.kraken = phoenix6.hardware.TalonFX(1, "rio")
       self.joystick = wpilib.Joystick(0)
       self.last_print_time = 0
       self.print_interval = 3  
       
       print("Iniciar teste kraken")

    def teleopPeriodic(self):
        if self.joystick.getRawButton(1):
            self.kraken.set(1)
            current_time = wpilib.Timer.getFPGATimestamp()
            if current_time - self.last_print_time >= self.print_interval:
                print("Kraken ativado")
                self.last_print_time = current_time 
            
            
        else:
            self.kraken.set(0)
            
            current_time = wpilib.Timer.getFPGATimestamp()
            if current_time - self.last_print_time >= self.print_interval:
                print("Kraken desativado")
                self.last_print_time = current_time
    
    def simulationPeriodic(self):
        output = self.kraken.get()
        print(f"Kraken Output: {output}")