// Declarative CI/CD pipeline: Git -> Build/Test (Jenkins) -> Package/Deploy (Docker)
pipeline {
    agent any

    environment {
        IMAGE_NAME = 'online-banking'
        IMAGE_TAG  = "${env.BUILD_NUMBER}"
    }

    options {
        timestamps()
        timeout(time: 15, unit: 'MINUTES')
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm            // pulls the latest commit from Git
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    python3 -m venv .venv
                    . .venv/bin/activate
                    pip install --upgrade pip
                    pip install -r requirements-dev.txt
                '''
            }
        }

        stage('Lint') {
            steps {
                sh '. .venv/bin/activate && flake8 bank tests wsgi.py'
            }
        }

        stage('Unit & Integration Tests') {
            steps {
                sh '''
                    . .venv/bin/activate
                    mkdir -p reports
                    pytest --junitxml=reports/junit.xml --cov=bank --cov-report=xml:reports/coverage.xml
                '''
            }
            post {
                always { junit 'reports/junit.xml' }   // test results shown in Jenkins UI
            }
        }

        stage('Build Docker Image') {
            steps {
                sh 'docker build -t ${IMAGE_NAME}:${IMAGE_TAG} -t ${IMAGE_NAME}:latest .'
            }
        }

        stage('Smoke Test Container') {
            steps {
                sh '''
                    docker rm -f bank-smoke || true
                    docker run -d --name bank-smoke -p 5055:5000 ${IMAGE_NAME}:${IMAGE_TAG}
                    for i in 1 2 3 4 5 6 7 8 9 10; do
                        curl -fs http://localhost:5055/health && break || sleep 2
                    done
                    curl -fs http://localhost:5055/health
                '''
            }
            post {
                always { sh 'docker rm -f bank-smoke || true' }
            }
        }

        stage('Deploy') {
            when { branch 'main' }       // deploy only from main
            steps {
                sh 'docker compose up -d --build'
            }
        }
    }

    post {
        success { echo "Build #${env.BUILD_NUMBER} succeeded - image ${IMAGE_NAME}:${IMAGE_TAG}" }
        failure { echo 'Pipeline failed - check the stage logs above.' }
    }
}
