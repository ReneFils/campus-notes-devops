pipeline {
    agent any

    options {
        disableConcurrentBuilds()
    }

    stages {

        stage('Build') {
            steps {
                echo 'Building Campus Notes Docker image...'

                bat 'docker --version'

                bat 'docker build --build-arg APP_VERSION=v1 -t campus-notes:v1 .'

                bat 'docker images campus-notes'
            }
        }
    }

    post {
        success {
            echo 'Campus Notes build completed successfully!'
        }

        failure {
            echo 'Build failed. Check the console output.'
        }
    }
}