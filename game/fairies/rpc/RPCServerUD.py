from panda3d.core import ConfigVariableString

from direct.directnotify.DirectNotifyGlobal import directNotify
from direct.distributed.PyDatagram import PyDatagram

from game.otp.ai import AIMsgTypes
from game.otp.otpbase import OTPLocalizer

from werkzeug.wrappers import Request, Response
from werkzeug.serving import run_simple, WSGIRequestHandler

from jsonrpc import JSONRPCResponseManager, dispatcher
from threading import Thread


class RPCServerUD:
    notify = directNotify.newCategory('RPCServerUD')

    def __init__(self, air):
        self.air = air

        # Start up the RPC service thread.
        Thread(target = self.startup, daemon = True).start()

    @Request.application
    def application(self, request):
        # Dispatcher is dictionary {<method_name>: callable}.
        dispatcher['echo'] = lambda s: s
        dispatcher['add'] = lambda a, b: a + b
        dispatcher['action'] = self.handleAction

        response = JSONRPCResponseManager.handle(request.data, dispatcher)
        return Response(response.json, mimetype = 'application/json')

    def handleAction(self, secretKey, action, arguments):
        if secretKey != ConfigVariableString('api-token').value:
            return 'Nice try.'

        if action == 'systemMessage':
            message = arguments[0]
            self.air.sendSystemMessage("ADMIN: " + message)
            return 'Broadcasted system message to shard.'
        elif action == 'warnPlayer':
            avId = int(arguments[0])
            reason = str(arguments[1])
            self.air.sendSystemMessageAcknowledge(avId, reason)
            return 'Warned avatar.'
        elif action == 'retrieveAccountId':
            playToken = str(arguments[0])
            account = self.air.mongoInterface.mongodb.accounts.find_one({'username': playToken})

            response = 'No account found associated with %s!' % (playToken)

            if account:
                response = 'The accountId associated with %s is %s.' % (playToken, account['_id'])

            return response
        elif action == 'ejectAll':
            dg = PyDatagram()
            dg.addServerHeader(AIMsgTypes.CHANNEL_CLIENT_BROADCAST, self.air.ourChannel, AIMsgTypes.CLIENT_AGENT_EJECT)
            dg.addUint16(151)
            dg.addString(OTPLocalizer.CRBootedReasons[151])
            self.air.send(dg)
            return 'Ejected all clients.'

        return 'Unhandled action.'

    def startup(self):
        WSGIRequestHandler.timeout = 10

        run_simple('0.0.0.0', 7969, self.application, threaded = True)
