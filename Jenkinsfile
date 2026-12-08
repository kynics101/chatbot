// NetBot-L1 CI pipeline: runs on every new commit pushed to GitHub.
// Works on Windows (bat) and Linux (sh) Jenkins agents.
// Requirement: Python 3 must be on the PATH of the account that runs Jenkins.

def runCmd(String cmd) {
    if (isUnix()) { sh cmd } else { bat cmd }
}

pipeline {
    agent any

    options {
        timestamps()
        timeout(time: 15, unit: 'MINUTES')
    }

    triggers {
        githubPush()   // fires when GitHub sends a push webhook to Jenkins
    }

    environment {
        PYTHON_CMD = 'python'          // change to 'py' if 'python' is not found
        PYTHONUTF8 = '1'
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Install') {
            steps {
                script { runCmd("${env.PYTHON_CMD} -m venv .venv") }
                script {
                    def py = isUnix() ? '.venv/bin/python' : '.venv\\Scripts\\python'
                    runCmd("${py} -m pip install --upgrade pip")
                    runCmd("${py} -m pip install -r requirements.txt -r requirements-dev.txt")
                }
            }
        }

        stage('Lint') {
            steps {
                // Style problems turn the build yellow (UNSTABLE) but do not stop it.
                catchError(buildResult: 'SUCCESS', stageResult: 'UNSTABLE') {
                    script {
                        def py = isUnix() ? '.venv/bin/python' : '.venv\\Scripts\\python'
                        runCmd("${py} -m flake8 .")
                    }
                }
            }
        }

        stage('Test') {
            steps {
                script {
                    def py = isUnix() ? '.venv/bin/python' : '.venv\\Scripts\\python'
                    runCmd("${py} -m pytest -q --junitxml=test-results.xml")
                }
            }
            post {
                always {
                    junit allowEmptyResults: true, testResults: 'test-results.xml'
                }
            }
        }
    }

    post {
        success {
            echo "BUILD SUCCESS: all unit tests passed."
            // Optional: post the status to Webex here (store the token as a Jenkins credential).
        }
        failure {
            echo "BUILD FAILED: check the Test stage output."
        }
    }
}
