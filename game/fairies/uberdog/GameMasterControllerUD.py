from direct.distributed.DistributedObjectGlobalUD import DistributedObjectGlobalUD

from game.otp.ai import AIMsgTypes


class GameMasterControllerUD(DistributedObjectGlobalUD):
    def __init__(self, air) -> None:
        super().__init__(air)

    def announce(self, message: str) -> None:
        self.sendUpdateToChannel(
            AIMsgTypes.CHANNEL_CLIENT_BROADCAST,
            "setMessage",
            [message, 0],
        )

    def playSound(self, soundId: int) -> None:
        self.sendUpdateToChannel(
            AIMsgTypes.CHANNEL_CLIENT_BROADCAST,
            "setSound",
            [soundId],
        )

    def triggerHotspot(self, hotspotId: int, frame: int) -> None:
        self.sendUpdateToChannel(
            AIMsgTypes.CHANNEL_CLIENT_BROADCAST,
            "triggerHotspot",
            [hotspotId, frame],
        )

    def setMessage(self, message: str, extra: int) -> None:
        self.announce(message)

    def setSound(self, soundId: int) -> None:
        self.playSound(soundId)
