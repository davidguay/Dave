# Job Cité - Deployment Guide

## Environment Variables for Production Deployment

### Backend Environment Variables

Configure these environment variables in your Emergent deployment:

```bash
# MongoDB Configuration (REQUIRED)
MONGO_URL=mongodb+srv://<username>:<password>@<cluster>.mongodb.net/?retryWrites=true&w=majority
DATABASE_NAME=jobcite_prod

# JWT Configuration (REQUIRED)
JWT_SECRET_KEY=your-super-secure-production-jwt-secret-key

# Optional - Defaults provided
PORT=8001
```

### Frontend Environment Variables

```bash
# Backend API URL (REQUIRED)
REACT_APP_BACKEND_URL=https://your-production-backend-url.com

# Optional
WDS_SOCKET_PORT=443
```

## MongoDB Atlas Setup

1. **Create MongoDB Atlas Account**
   - Go to https://www.mongodb.com/cloud/atlas
   - Create a new cluster (M0 free tier works for testing)

2. **Configure Database User**
   - Go to Database Access
   - Create a new database user with read/write permissions
   - Note the username and password

3. **Network Access**
   - Go to Network Access
   - Add IP address 0.0.0.0/0 (allows access from anywhere)
   - Or add your specific deployment IP ranges

4. **Get Connection String**
   - Go to Clusters → Connect → Connect your application
   - Choose MongoDB driver version
   - Copy the connection string
   - Replace `<password>` with your database user password
   - Replace `<dbname>` with your database name (e.g., `jobcite_prod`)

## Deployment Steps

1. **Configure Environment Variables**
   - Set all required environment variables in your Emergent deployment settings
   - Ensure MONGO_URL points to your Atlas cluster
   - Set DATABASE_NAME to a production-appropriate name (e.g., `jobcite_prod`)
   - Set a strong JWT_SECRET_KEY

2. **Deploy**
   - Push your code changes
   - Use Emergent's deployment feature
   - Monitor deployment logs for any issues

3. **Verify Deployment**
   - Access `/health` endpoint to verify service health
   - Check MongoDB connection status
   - Test basic API functionality

## Health Check Endpoints

- **Root Health Check**: `GET /health`
  - Returns comprehensive service status
  - Includes MongoDB connection test
  - Used by deployment monitoring

- **API Health Check**: `GET /api/health`
  - Simple health check
  - Returns basic "OK" status

## Database Migration

The application will automatically create collections as needed. No manual migration is required.

## Security Notes

1. **Never commit production secrets** to version control
2. **Use strong passwords** for MongoDB Atlas users
3. **Rotate JWT secrets** regularly
4. **Monitor access logs** for unusual activity
5. **Enable MongoDB Atlas security features**

## Troubleshooting

### MongoDB Connection Issues
- Verify connection string format
- Check username/password
- Ensure IP address is whitelisted
- Test connection using MongoDB Compass

### Authentication Errors
- Verify JWT_SECRET_KEY is set
- Check database user permissions
- Ensure MongoDB user has correct roles

### Deployment Failures
- Check all environment variables are set
- Verify MongoDB Atlas connectivity
- Review deployment logs for specific errors

## Support

For deployment issues, check:
1. Environment variable configuration
2. MongoDB Atlas setup
3. Network connectivity
4. Application logs