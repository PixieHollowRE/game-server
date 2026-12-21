from direct.distributed.PyDatagram import PyDatagram

from game.otp.ai import AIMsgTypes
from game.otp.otpbase import OTPLocalizer

class ServerBase:
    def __init__(self):
        self.serverType = config.GetString('server-type', 'dev')

    def isProdServer(self):
        return self.serverType == 'prod'

    def GetPuppetConnectionChannel(self, doId):
        # Only actual AI and UD objects will have this function, so it is copy pasted here.
        return doId + (1 << 32)

    def sendSystemMessage(self, message):
        simbase.air.gameMasterController.announce(message)

    def sendSystemMessageAcknowledge(self, avId, message):
        simbase.air.sendUpdateToDoId(
            "GameMasterController",
            "setMessage",
            simbase.air.gameMasterController.doId,
            ["ADMIN: " + message, 0],
            channelId=self.GetPuppetConnectionChannel(avId),
        )

    # Custom: Sunrise specific
    def kickChannel(self, channel, reason, message):
        dg = PyDatagram()
        dg.addServerHeader(channel, 0, AIMsgTypes.CLIENT_AGENT_EJECT)
        dg.addUint16(reason)
        dg.addString(message)
        self.send(dg)

    def handleUnauthorizedEvent(self, senderId):
        reason = 126
        message = OTPLocalizer.CRBootedReasons[reason]
        self.kickChannel(self.GetPuppetConnectionChannel(senderId), reason, message)
