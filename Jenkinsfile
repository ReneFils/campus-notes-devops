
pipeline {
    agent any

    options {
        disableConcurrentBuilds()
    }

    environment {
        COMPOSE_EXE = 'C:\\Users\\filsa\\AppData\\Local\\Programs\\DockerDesktop\\resources\\bin\\docker-compose.exe'

        DOCKER_HOST = 'npipe:////./pipe/dockerDesktopLinuxEngine'
        DOCKER_CONTEXT = ''
        DOCKER_API_VERSION = ''
    }

    stages {

        stage('Environment Check') {
            steps {
                echo 'Checking Docker environment...'

                bat 'whoami'
                bat 'where docker'
                bat 'docker version'
                bat 'echo %DOCKER_HOST%'
                bat '"%COMPOSE_EXE%" version'
                bat 'docker ps'
            }
        }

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

                bat '"%COMPOSE_EXE%" -p campus-notes-devops-ci up -d --wait --no-build'

                bat '"%COMPOSE_EXE%" -p campus-notes-devops-ci ps'

                echo 'Executing integration tests...'

                bat '"%COMPOSE_EXE%" -p campus-notes-devops-ci exec -T web python -m pytest -p no:cacheprovider -v tests/test_integration.py'
            }

            post {
                always {
                    echo 'Collecting container status...'

                    bat returnStatus: true,
                        script: '"%COMPOSE_EXE%" -p campus-notes-devops-ci ps -a'

                    echo 'Collecting container logs...'

                    bat returnStatus: true,
                        script: '"%COMPOSE_EXE%" -p campus-notes-devops-ci logs --no-color'

                    echo 'Cleaning up testing environment...'

                    bat '"%COMPOSE_EXE%" -p campus-notes-devops-ci down -v'
                }
            }
        }

        stage('SAST') {
            steps {
                echo 'Performing static application security testing...'

                bat 'docker run --rm campus-notes:v1 bandit -r app.py -ll'

                echo 'Security scan completed successfully!'
            }
        }
    }

    post {
        success {
            echo 'Build, automated tests and security scan passed!'
        }

        failure {
            echo 'Pipeline failed. Check the console output.'
        }
    }
}
