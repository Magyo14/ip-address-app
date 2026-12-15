// Declarative Jenkins pipeline - IP Geolocation & Network Mapper
// Jenkins polls GitHub every 2 minutes and builds each new commit.
// Runs on Linux and Windows agents: py() picks the right virtualenv path.

def py(String args) {
    if (isUnix()) {
        sh ".venv/bin/python ${args}"
    } else {
        bat ".venv\\Scripts\\python ${args}"
    }
}

pipeline {
    agent any

    options {
        timestamps()
        timeout(time: 15, unit: 'MINUTES')
        buildDiscarder(logRotator(numToKeepStr: '20'))
    }

    triggers {
        pollSCM('H/2 * * * *')
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Setup Environment') {
            steps {
                script {
                    if (isUnix()) {
                        sh 'python3 -m venv .venv'
                    } else {
                        bat 'python -m venv .venv'
                    }
                }
                py('-m pip install --upgrade pip')
                py('-m pip install -r requirements-dev.txt')
            }
        }

        stage('Lint') {
            steps {
                py('-m flake8 ipgeo tests main.py --max-line-length=100')
            }
        }

        stage('Unit Tests') {
            steps {
                py('-m pytest --junitxml=reports/junit.xml -v')
            }
        }

        stage('Smoke Test (CLI)') {
            steps {
                py('main.py --version')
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
