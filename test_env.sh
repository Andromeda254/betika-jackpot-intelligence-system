
# Test Environment Variable Loading
echo 'Testing environment variable loading...'
if [ -f '.env' ]; then
    echo '✅ .env file found'
    source .env
    echo '✅ Environment variables loaded from .env'
else
    echo '❌ .env file not found'
fi

echo 'BETIKA_USERNAME: '''✗ Not set''
echo 'BETIKA_PASSWORD: '''✗ Not set''

