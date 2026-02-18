import constants
from photonlibpy import PhotonCamera
from typing import Optional, Tuple
from utils import Utils
from abc import ABC, abstractmethod
from limelight import Limelight
from limelightresults import parse_results
from wpinet import PortForwarder
from photonlibpy.targeting.photonTrackedTarget import PhotonTrackedTarget
from wpimath.units import degreesToRadians
from wpilib import RobotBase
from wpilib import I2C,SmartDashboard
import time
class Camera(ABC):
    @abstractmethod
    def getYawFromTag(self, tag: int) -> float:
        pass

    @abstractmethod
    def getYawAndRangeFromTag(self, tag: int) -> Tuple[float, float]:
        pass


class PhotonVisionCamera(Camera):
    def __init__(self, camera: str) -> None:
        self.camera = PhotonCamera(camera)

    def getBestTarget(self) -> Optional[PhotonTrackedTarget]:
        result = self.camera.getLatestResult()
        if result.hasTargets():
            target = result.getBestTarget()
            return target
        return None

    def getYawFromTag(self, tag: int) -> float:
        results = self.camera.getAllUnreadResults()
        if len(results) > 0:
            result = results[-1]
            for target in result.getTargets():
                if target.getFiducialId() == tag:
                    return target.getYaw()
        return -1

    def getYawAndRangeFromTag(self, tag: int) -> Tuple[float, float]:
        results = self.camera.getAllUnreadResults()
        target_range = 0
        if len(results) > 0:
            result = results[-1]
            for target in result.getTargets():
                if target.getFiducialId() == tag:
                    target_range = Utils.calculateDistanceToTargetMeters(
                        constants.kCameraHeightMeters,
                        constants.kTargetHeightMeters,
                        constants.kCameraPitchRadians,
                        degreesToRadians(target.getPitch()),
                    )
                    return target.getYaw(), target_range
        return -1, -1


class LimelightCamera(Camera):
    def __init__(self, camera: str) -> None:
        self.limelight = None
        
        if not RobotBase.isSimulation():
            self.limelight = Limelight(camera)
            self.limelight.pipeline_switch(0)

        PortForwarder.getInstance().add(*constants.kLimelightPortForwarder)

    def getYawFromTag(self, tag: int) -> float:
        if self.limelight is None:
            return -1
        
        result = self.limelight.get_results()
        parsed_result = parse_results(result)

        for target in parsed_result.fiducialResults:
            if target.fiducial_id == tag:
                return target.target_x_degrees  # yaw

        return -1

    def getYawAndRangeFromTag(self, tag: int) -> Tuple[float, float]:
        return 0, 0

class Pixy2(Subsystem):

    def __init__(self):
        super().__init__()
        self.i2c = I2C(I2C.Port.kOnboard, 0x54)
        self.quantidade = 0

    def getBlocks(self):

        
        request = bytearray([0xae, 0xc1, 0x20, 0x02, 0xff, 0xff])
        self.i2c.writeBulk(request)

        buffer = bytearray(32)
        error = self.i2c.readOnly(buffer)

        if error:
            return 0

        
        if buffer[0] == 0xae and buffer[1] == 0xc1:
            return buffer[5]  

        return 0

    def periodic(self):

        self.quantidade = self.getBlocks()

        SmartDashboard.putBoolean("Tem Bola", self.quantidade > 0)
        SmartDashboard.putNumber("Quantidade de Bolas", self.quantidade)


class DriverCamera(Camera):
    pass
