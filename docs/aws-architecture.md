# AWS Architecture for E-commerce Data Pipeline

Serverless, event-driven architecture optimized for cost and scalability.

## Architecture Overview

```mermaid
graph TB
    subgraph "Data Ingestion Layer"
        S3_Raw[S3 Raw Data Bucket<br/>transactions.json<br/>chargebacks.csv<br/>orders.json]
        EventBridge[EventBridge<br/>Schedule: Daily/Hourly]
    end
    
    subgraph "Processing Layer"
        Lambda_Trigger[Lambda Trigger<br/>Orchestrator]
        ECS_Fargate[ECS Fargate<br/>Pipeline Execution<br/>Spot Instances]
        CloudWatch_Logs[CloudWatch Logs<br/>Execution Logs]
    end
    
    subgraph "Storage Layer"
        S3_Processed[S3 Processed Data<br/>Parquet Format<br/>Partitioned by Date]
        RDS_Aurora[RDS Aurora Serverless<br/>Financial Metrics<br/>Auto-scaling]
        Athena[Amazon Athena<br/>Ad-hoc Queries]
        QuickSight[Amazon QuickSight<br/>Dashboards]
    end
    
    subgraph "Monitoring Layer"
        CloudWatch_Metrics[CloudWatch Metrics<br/>Pipeline KPIs]
        CloudWatch_Alarms[CloudWatch Alarms<br/>Failure Alerts]
        SNS[SNS Topics<br/>Notifications]
    end
    
    S3_Raw -->|S3 Event| EventBridge
    EventBridge -->|Trigger| Lambda_Trigger
    Lambda_Trigger -->|Start Task| ECS_Fargate
    ECS_Fargate -->|Read| S3_Raw
    ECS_Fargate -->|Write Logs| CloudWatch_Logs
    ECS_Fargate -->|Write Results| S3_Processed
    ECS_Fargate -->|Write Metrics| RDS_Aurora
    ECS_Fargate -->|Publish Metrics| CloudWatch_Metrics
    CloudWatch_Metrics -->|Threshold| CloudWatch_Alarms
    CloudWatch_Alarms -->|Alert| SNS
    S3_Processed -->|Query| Athena
    RDS_Aurora -->|Visualize| QuickSight
    Athena -->|Visualize| QuickSight
```

## Component Details

### Data Ingestion

**S3 Buckets:**
- Raw Data Bucket: Receives incoming data files (JSON/CSV)
  - Versioning enabled for data recovery
  - Server-side encryption (SSE-S3 or SSE-KMS)
  - Object lifecycle policies
- Event Notifications: Trigger processing on file upload

**EventBridge:**
- Scheduled triggers (daily/hourly) for batch processing
- Event-driven triggers for real-time processing
- Rule-based routing to Lambda orchestrator

### Processing

**Lambda Orchestrator:**
- Lightweight trigger function
- Validates file format and size
- Initiates ECS Fargate task
- Cost: ~$0.20/million requests

**ECS Fargate (Primary Processing):**
- Runs Python pipeline in containerized environment
- Configuration:
  - vCPU: 2-4 (auto-scaling based on data volume)
  - Memory: 8-16 GB
  - Spot instances for 70% cost savings
- Container Image: Python 3.9+ with pandas, pydantic
- Task Definition: Parameterized for different data volumes
- Auto-scaling: Based on queue depth or schedule

### Storage

**S3 Processed Data:**
- Format: Apache Parquet (columnar, compressed)
- Partitioning: By date (year/month/day) for efficient queries
- Lifecycle Policies:
  - Transition to S3 Intelligent-Tiering after 90 days
  - Archive to Glacier after 1 year
  - Delete after 7 years (compliance)

**RDS Aurora Serverless v2:**
- Stores aggregated financial metrics
- Auto-scaling: 0.5-16 ACUs based on load
- Features:
  - Multi-AZ for high availability
  - Automated backups (30-day retention)
  - Read replicas for analytics queries
- Cost: Pay-per-second, scales to zero when idle

**Amazon Athena:**
- Serverless SQL queries on S3 data
- Cost: $5 per TB scanned
- Use for ad-hoc analysis and historical queries

**QuickSight:**
- Business intelligence dashboards
- Direct integration with RDS and Athena
- Cost: $24/month (authors)

### Monitoring

**CloudWatch Metrics:**
- Pipeline execution time
- Success/failure rates
- Data volume processed
- Chargeback detection rates
- Custom business metrics

**CloudWatch Alarms:**
- Pipeline failures
- Data quality issues
- Processing time > SLA
- High error rates

**SNS Notifications:**
- Email/SMS alerts for critical failures
- Integration with PagerDuty/Slack
- Daily summary reports

## Cost Optimization

### Compute Optimization
1. **ECS Fargate Spot**: 70% cost reduction
   - Use for non-critical batch processing
   - Graceful handling of interruptions
2. **Lambda for Light Tasks**: More cost-effective for small files
3. **Aurora Serverless**: Scales to zero during idle periods
4. **Reserved Capacity**: For predictable workloads

### Storage Optimization
1. **S3 Intelligent-Tiering**: Automatic cost optimization
2. **Parquet Format**: 80% smaller than JSON, faster queries
3. **Lifecycle Policies**: Automatic archival and deletion
4. **Athena**: Only pay for queries run, no idle costs

### Estimated Monthly Costs (1GB/day)
- S3 Storage: $0.50
- ECS Fargate (Spot): $15
- Lambda: $0.20
- RDS Aurora Serverless: $50-100
- CloudWatch: $10
- **Total**: ~$75-125/month

### Estimated Monthly Costs (100GB/day)
- S3 Storage: $50
- ECS Fargate (Spot): $200
- Lambda: $1
- RDS Aurora Serverless: $200-400
- CloudWatch: $30
- Athena: $20
- **Total**: ~$500-700/month

## Scaling Considerations

### Vertical Scaling
- **Small**: <1GB/day → 2 vCPU, 8GB RAM
- **Medium**: 1-10GB/day → 4 vCPU, 16GB RAM
- **Large**: 10-100GB/day → 8 vCPU, 32GB RAM
- **Very Large**: >100GB/day → AWS Glue with Spark

### Horizontal Scaling
- **Parallel Processing**: Split files by date/category
- **ECS Task Count**: Auto-scale from 1-10 tasks
- **Lambda Concurrency**: Up to 1000 concurrent executions
- **Read Replicas**: Scale out read traffic for RDS

### Performance Optimization
- **Caching**: ElastiCache for frequently accessed metrics
- **Indexing**: Proper database indexes on query patterns
- **Partitioning**: Fine-grained partitioning for large tables
- **Compression**: Use Parquet + Snappy compression

## Security & Compliance

1. **Encryption**:
   - At-rest: S3, RDS, EBS encryption
   - In-transit: TLS 1.2+ for all connections
   - Key Management: AWS KMS with rotation

2. **Access Control**:
   - IAM roles with least privilege
   - S3 bucket policies
   - VPC with private subnets
   - Security groups for network isolation

3. **Audit & Compliance**:
   - CloudTrail for API logging
   - AWS Config for compliance monitoring
   - Data retention policies (GDPR, PCI-DSS)
   - Regular security audits

## Deployment Strategy

1. **Infrastructure as Code**: Terraform or CloudFormation
2. **CI/CD Pipeline**: CodePipeline + CodeBuild
3. **Container Registry**: ECR for Docker images
4. **Blue/Green Deployment**: Zero-downtime updates
5. **Testing**: Separate dev/staging/prod environments

## Disaster Recovery

- **RTO**: 1 hour (Recovery Time Objective)
- **RPO**: 24 hours (Recovery Point Objective)
- **Backup Strategy**:
  - Automated RDS snapshots (daily)
  - S3 versioning and cross-region replication
  - Infrastructure code in version control
- **Failover**: Multi-AZ RDS, S3 cross-region replication

## Deployment Example (Terraform)

```hcl
# ECS Fargate Task Definition
resource "aws_ecs_task_definition" "pipeline" {
  family                   = "ecommerce-pipeline"
  network_mode             = "awsvpc"
  requires_compatibilities = ["FARGATE"]
  cpu                      = "2048"
  memory                   = "8192"

  container_definitions = jsonencode([{
    name      = "pipeline"
    image     = "YOUR_ECR_REPO:latest"
    essential = true
    environment = [
      { name = "LOG_LEVEL", value = "INFO" }
    ]
    logConfiguration = {
      logDriver = "awslogs"
      options = {
        awslogs-group         = aws_cloudwatch_log_group.pipeline.name
        awslogs-region        = var.aws_region
        awslogs-stream-prefix = "ecs"
      }
    }
  }])
}

# ECS Service
resource "aws_ecs_service" "pipeline" {
  name            = "ecommerce-pipeline"
  cluster         = aws_ecs_cluster.main.id
  task_definition = aws_ecs_task_definition.pipeline.arn
  launch_type     = "FARGATE"
  desired_count   = 1

  network_configuration {
    subnets          = var.private_subnet_ids
    security_groups  = [aws_security_group.ecs.id]
    assign_public_ip = false
  }
}

# Lambda Orchestrator
resource "aws_lambda_function" "orchestrator" {
  filename      = "orchestrator.zip"
  function_name = "pipeline-orchestrator"
  role          = aws_iam_role.lambda_role.arn
  handler       = "index.handler"
  runtime       = "python3.9"

  environment {
    variables = {
      ECS_CLUSTER = aws_ecs_cluster.main.name
      ECS_TASK_DEF = aws_ecs_task_definition.pipeline.arn
    }
  }
}

# EventBridge Schedule
resource "aws_scheduler_schedule" "daily_pipeline" {
  name       = "daily-pipeline-trigger"
  expression = "cron(0 2 * * ? *)"  # 2 AM UTC daily

  flexible_time_window {
    mode = "OFF"
  }

  target {
    arn      = aws_lambda_function.orchestrator.arn
    role_arn = aws_iam_role.eventbridge_role.arn
  }
}
```

---

For questions or deployment support, refer to the [README](../README.md).
