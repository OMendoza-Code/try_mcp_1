import json
import boto3
import asyncio
import subprocess
import os
from typing import Dict, Any

# Cliente Bedrock
bedrock = boto3.client('bedrock-runtime', region_name='us-east-1')

def lambda_handler(event: Dict[str, Any], context) -> Dict[str, Any]:
    """
    Lambda handler que integra Bedrock con MCP para consultas de infraestructura AWS
    """
    try:
        # Parsear el mensaje del usuario
        body = json.loads(event.get('body', '{}'))
        user_message = body.get('message', '')
        
        if not user_message:
            return {
                'statusCode': 400,
                'headers': {
                    'Access-Control-Allow-Origin': '*',
                    'Access-Control-Allow-Headers': 'Content-Type',
                    'Access-Control-Allow-Methods': 'POST, OPTIONS'
                },
                'body': json.dumps({'error': 'Mensaje requerido'})
            }
        
        # Ejecutar consulta con MCP
        response = asyncio.run(process_aws_query(user_message))
        
        return {
            'statusCode': 200,
            'headers': {
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Headers': 'Content-Type',
                'Access-Control-Allow-Methods': 'POST, OPTIONS'
            },
            'body': json.dumps({'response': response})
        }
        
    except Exception as e:
        print(f"Error: {str(e)}")
        return {
            'statusCode': 500,
            'headers': {
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Headers': 'Content-Type',
                'Access-Control-Allow-Methods': 'POST, OPTIONS'
            },
            'body': json.dumps({'error': f'Error interno: {str(e)}'})
        }

async def process_aws_query(user_message: str) -> str:
    """
    Procesa la consulta del usuario usando Bedrock + MCP
    """
    try:
        # Determinar si necesita información de AWS
        if needs_aws_info(user_message):
            # Ejecutar comando AWS CLI relevante
            aws_data = await execute_aws_command(user_message)
            
            # Crear prompt con contexto AWS
            prompt = f"""
            Usuario pregunta: {user_message}
            
            Datos de AWS obtenidos:
            {aws_data}
            
            Responde de manera clara y concisa basándote en los datos proporcionados.
            """
        else:
            prompt = user_message
        
        # Llamar a Bedrock
        response = bedrock.invoke_model(
            modelId='anthropic.claude-3-sonnet-20240229-v1:0',
            body=json.dumps({
                'messages': [
                    {
                        'role': 'user', 
                        'content': prompt
                    }
                ],
                'max_tokens': 1000,
                'temperature': 0.1
            })
        )
        
        # Parsear respuesta
        result = json.loads(response['body'].read())
        return result['content'][0]['text']
        
    except Exception as e:
        return f"Error procesando consulta: {str(e)}"

def needs_aws_info(message: str) -> bool:
    """
    Determina si la consulta necesita información de AWS
    """
    aws_keywords = [
        'instancia', 'ec2', 's3', 'bucket', 'lambda', 'rds', 
        'cloudwatch', 'vpc', 'subnet', 'security group',
        'cuánto', 'cuántas', 'listar', 'mostrar', 'factura',
        'costo', 'precio', 'alarma', 'métrica'
    ]
    
    message_lower = message.lower()
    return any(keyword in message_lower for keyword in aws_keywords)

async def execute_aws_command(user_message: str) -> str:
    """
    Ejecuta comando AWS CLI basado en la consulta del usuario
    """
    try:
        # Mapear consultas comunes a comandos AWS CLI
        message_lower = user_message.lower()
        
        if 'instancia' in message_lower or 'ec2' in message_lower:
            cmd = [
                'aws', 'ec2', 'describe-instances',
                '--query', 'Reservations[*].Instances[*].[InstanceId,InstanceType,State.Name,Tags[?Key==`Name`].Value|[0]]',
                '--output', 'table'
            ]
        elif 's3' in message_lower or 'bucket' in message_lower:
            cmd = ['aws', 's3', 'ls']
        elif 'lambda' in message_lower:
            cmd = [
                'aws', 'lambda', 'list-functions',
                '--query', 'Functions[*].[FunctionName,Runtime,LastModified]',
                '--output', 'table'
            ]
        elif 'rds' in message_lower:
            cmd = [
                'aws', 'rds', 'describe-db-instances',
                '--query', 'DBInstances[*].[DBInstanceIdentifier,DBInstanceClass,DBInstanceStatus]',
                '--output', 'table'
            ]
        else:
            # Comando genérico para listar recursos
            cmd = ['aws', 'resourcegroupstaggingapi', 'get-resources', '--output', 'table']
        
        # Ejecutar comando
        process = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=30
        )
        
        if process.returncode == 0:
            return process.stdout
        else:
            return f"Error ejecutando comando AWS: {process.stderr}"
            
    except subprocess.TimeoutExpired:
        return "Timeout ejecutando comando AWS"
    except Exception as e:
        return f"Error: {str(e)}"