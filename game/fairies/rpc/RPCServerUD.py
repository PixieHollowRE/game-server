from panda3d.core import ConfigVariableString

from direct.directnotify.DirectNotifyGlobal import directNotify
from direct.distributed.PyDatagram import PyDatagram

from game.otp.ai import AIMsgTypes
from game.otp.otpbase import OTPLocalizer

from werkzeug.wrappers import Request, Response
from werkzeug.serving import run_simple, WSGIRequestHandler

from jsonrpc import JSONRPCResponseManager, dispatcher
from threading import Thread

import requests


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
        elif action == 'kickPlayer':
            if len(arguments) == 1:
                avId = int(arguments[0])
                reason = 152
                # message = arguments[1]
                message = OTPLocalizer.CRBootedReasons[reason]
                self.air.kickChannel(self.air.GetPuppetConnectionChannel(avId), reason, message)
                return 'Kicked player from server.'
        elif action == 'banPlayer':
            avatarId = int(arguments[0])

            banReason = 'N/A'
            if len(arguments) > 1:
                banReason = str(arguments[1])

            # Query the avatar to get some account information.
            fairy = self.air.mongoInterface.mongodb.fairies.find_one(
                {'_id': avatarId},
                {'ownerAccount': 1, 'accountId': 1},
            )
            playToken = fairy.get('ownerAccount') if fairy else None
            if not playToken and fairy and fairy.get('accountId') is not None:
                account = self.air.mongoInterface.mongodb.accounts.find_one(
                    {'_id': fairy['accountId']},
                    {'username': 1},
                )
                if account:
                    playToken = account.get('username')
            if not playToken:
                return 'Failed to retrieve the account for avatar %d.' % avatarId

            reason = 152
            message = OTPLocalizer.CRBootedReasons[reason]
            self.air.kickChannel(self.air.GetPuppetConnectionChannel(avatarId), reason, message)

            endpointBase = ConfigVariableString('ban-endpoint-base', 'https://toontastic.sunrise.games/bans').value

            banData = {
                'username': playToken,
                'banReason': banReason,
                'secretKey': ConfigVariableString('secret-key').value
            }

            banResponse = requests.post('%s/BanAccount.php' % endpointBase, banData)

            return 'Banned %s: %s' % (playToken, banResponse.text)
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
