# AWS Infrastructure Chat with MCP

Chat interface que permite consultar tu infraestructura AWS usando Bedrock + MCP.

## Estructura del proyecto

```
├── ui/                 # Frontend React
├── lambda/            # Backend Lambda
├── terraform/         # Infraestructura
└── README.md
```

## Componentes

- **UI**: Interfaz de chat simple
- **Lambda**: Integración Bedrock + AWS CLI MCP Server  
- **Terraform**: Despliegue de infraestructura

## Flujo

Usuario → UI → API Gateway → Lambda → Bedrock + MCP → AWS CLI → Respuesta