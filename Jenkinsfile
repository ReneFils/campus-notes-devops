
pipeline {
    agent any

    options {
        disableConcurrentBuilds()
    }

    stages {

        stage('Build') {
            steps {
                echo 'Building Campus Notes Docker image...'

                bat 'docker build --build-arg APP_VERSION=v1 -t campus-notes:v1 .'
            }
        }

        stage('Unit Tests') {
            steps {
                echo 'Executing unit tests...'

                bat 'docker run --rm campus-notes:v1 python -m pytest -p no:cacheprovider -v tests/test_unit.py'
            }
        }

        stage('Integration Tests') {

            environment {
                HOST_PORT = '8087'
                DB_PASSWORD = 'campusdemo'
            }

            steps {
                echo 'Starting temporary testing environment...'

                bat 'docker compose -p campus-notes-devops-ci up -d --wait --no-build'

                echo 'Executing integration tests...'

                bat 'docker compose -p campus-notes-devops-ci exec -T web python -m pytest -p no:cacheprovider -v tests/test_integration.py'
            }

            post {
                always {
                    echo 'Cleaning up testing environment...'

                    bat 'docker compose -p campus-notes-devops-ci down -v'
                }
            }
        }
    }

    post {
        success {
            echo 'Build and all automated tests passed!'
        }

        failure {
            echo 'Pipeline failed. Check the console output.'
        }
    }
}
