from django.contrib.auth.models import User
from rest_framework import serializers
from .models import Calculation


class CalculationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Calculation
        fields = ['id', 'num1', 'num2', 'operation', 'result']
        read_only_fields = ['result']

    def validate(self, data):
        """
        Check that num1 and num2 are valid numbers.
        """
        if not isinstance(data.get('num1'), (int, float)):
            raise serializers.ValidationError("num1 must be a number.")
        if not isinstance(data.get('num2'), (int, float)):
            raise serializers.ValidationError("num2 must be a number.")
        return data

    def create(self, validated_data):
        num1 = validated_data['num1']
        num2 = validated_data['num2']
        operation = validated_data['operation']

        try:
            if operation == 'add':
                result = num1 + num2
            elif operation == 'subtract':
                result = num1 - num2
            elif operation == 'multiply':
                result = num1 * num2
            elif operation == 'divide':
                if num2 == 0:
                    raise serializers.ValidationError("Cannot divide by zero.")
                result = num1 / num2
            else:
                raise serializers.ValidationError("Invalid operation.")

            validated_data['result'] = result
            return Calculation.objects.create(**validated_data)

        except serializers.ValidationError as e:
            raise e
        except Exception as e:
            raise serializers.ValidationError(f"An error occurred during calculation: {e}")