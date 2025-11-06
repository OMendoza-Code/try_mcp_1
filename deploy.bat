@echo off
echo Desplegando AWS MCP Chat...

echo.
echo 1. Preparando Lambda...
cd lambda
if exist lambda_function.zip del lambda_function.zip
powershell -Command "Compress-Archive -Path lambda_function.py,requirements.txt -DestinationPath lambda_function.zip"
move lambda_function.zip ..\terraform\
cd ..

echo.
echo 2. Desplegando infraestructura con Terraform...
cd terraform
terraform init
terraform plan
terraform apply -auto-approve

echo.
echo 3. Obteniendo URL de API Gateway...
for /f "tokens=*" %%i in ('terraform output -raw api_gateway_url') do set API_URL=%%i
echo API Gateway URL: %API_URL%

echo.
echo 4. Configurando frontend...
cd ..\ui
echo REACT_APP_API_ENDPOINT=%API_URL% > .env

echo.
echo 5. Construyendo frontend...
call npm install
call npm run build

echo.
echo 6. Subiendo frontend a S3...
cd ..\terraform
for /f "tokens=*" %%i in ('terraform output -raw s3_bucket_name') do set BUCKET_NAME=%%i
aws s3 sync ..\ui\build\ s3://%BUCKET_NAME%/ --delete

echo.
echo Despliegue completado!
echo Frontend URL: 
terraform output s3_website_url
echo API URL: 
terraform output api_gateway_url

cd ..