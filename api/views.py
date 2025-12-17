import logging
from decimal import Decimal

from django.core.serializers import serialize
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.status import (
    HTTP_400_BAD_REQUEST, HTTP_404_NOT_FOUND,
    HTTP_201_CREATED, HTTP_500_INTERNAL_SERVER_ERROR)
from rest_framework.views import APIView

from api.serializers import ResultingTransferSerializer, NewTransferSerializer
from core.exceptions import InsufficientFundsException, WalletNotFound
from tt_tsc.db.repository import TransactionsRepository
from drf_spectacular.utils import extend_schema, OpenApiResponse, OpenApiRequest

from util.generated_serializer import generate_serializer


logger = logging.getLogger("api.views")


class TransferView(APIView):
    serializer_class = NewTransferSerializer
    repository: TransactionsRepository = None

    @extend_schema(
        request=OpenApiRequest(NewTransferSerializer),
        responses={
            HTTP_201_CREATED: OpenApiResponse(ResultingTransferSerializer),
            HTTP_404_NOT_FOUND: generate_serializer(
                'WalletNotFoundSerializer',
                error=str,
                wallet_id=int,
            ),
            HTTP_400_BAD_REQUEST: generate_serializer(
                'InsufficientFundsSerializer',
                error=str,
                wallet_id=int,
                required_amount=Decimal,
            ),
            HTTP_500_INTERNAL_SERVER_ERROR: generate_serializer(
                'InternalErrorSerializer',
                error=str,
            ),
        }
    )
    def post(self, request: OpenApiRequest):
        try:
            serializer = self.serializer_class(data=request.data)
            serializer.is_valid(raise_exception=True)

            request_data = serializer.validated_data

            transaction = self.repository.transfer(
                sender_id=request_data['sender_id'],
                receiver_id=request_data['receiver_id'],
                amount=request_data['amount']
            )
            response_data = ResultingTransferSerializer(transaction).data

            return Response(data=response_data, status=HTTP_201_CREATED)

        except WalletNotFound as e:
            return Response(
                data={'error': 'Wallet not found', 'wallet_id': e.wallet_id},
                status=HTTP_404_NOT_FOUND
            )

        except InsufficientFundsException as e:
            return Response(
                data={
                    'error': 'Insufficient funds',
                    'wallet_id': e.wallet_id,
                    'required_amount': e.deduction
                },
                status=HTTP_400_BAD_REQUEST
            )

        except ValidationError as e:
            detail = e.detail
            if 'non_field_errors' in detail:
                detail = ' '. join([str(i) for i in detail['non_field_errors']])

            return Response(
                data={'error': detail},
                status=HTTP_400_BAD_REQUEST
            )

        except Exception as e:
            logger.error(e)
            logger.exception('Internal Server Error')
            return Response(
                data={'error': 'Internal Server Error'},
                status=HTTP_500_INTERNAL_SERVER_ERROR
            )
