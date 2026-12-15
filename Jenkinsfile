// Declarative Jenkins pipeline - IP Geolocation & Network Mapper
// Triggered by a GitHub webhook (push / pull request) on every new commit.
pipeline {
    agent any

    options {
        timestamps()
        timeout(time: 15, unit: 'MINUTES')
        buildDiscarder(logRotator(numToKeepStr: '20'))
    }

    triggers {
        githubPush()
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Setup Environment') {
            steps {
                sh '''
                    python3 -m venv .venv
                    . .venv/bin/activate
                    python -m pip install --upgrade pip
                    pip install -r requirements-dev.txt
                '''
            }
        }

        stage('Lint') {
            steps {
                sh '''
                    . .venv/bin/activate
                    flake8 ipgeo tests main.py --max-line-length=100
                '''
            }
        }

        stage('Unit Tests') {
            steps {
                sh '''
                    . .venv/bin/activate
                    mkdir -p reports
                    pytest --junitxml=reports/junit.xml -v
                '''
            }
        }

        stage('Smoke Test (CLI)') {
            steps {
                sh '''
                    . .venv/bin/activate
                    python main.py --version
                '''
            }
        }
    }

    post {
        always {
            junit allowEmptyResults: true, testResults: 'reports/junit.xml'
        }
        success {
            echo 'BUILD SUCCESS - all checks passed.'
        }
        failure {
            echo 'BUILD FAILED - see console output and test report.'
        }
    }
}
