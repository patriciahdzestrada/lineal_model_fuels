pipeline {
    agent any

    stages {
        stage('Verificar Docker') {
            steps {
                sh '''
                    set -e
                    echo "Verificando Docker..."
                    docker --version
                    docker info
                '''
            }
        }

        stage('Construir imagen Docker') {
            steps {
                sh '''
                    set -e
                    docker build -t etl-pytest:${BUILD_NUMBER} .
                '''
            }
        }

        stage('Ejecutar pruebas pytest') {
            steps {
                script {
                    sh 'mkdir -p reports'

                    int resultadoPruebas = sh(
                        script: '''
                            docker run --rm \
                                -v "${WORKSPACE}/reports:/app/reports" \
                                etl-pytest:${BUILD_NUMBER} \
                                python -m pytest -v \
                                --junitxml=/app/reports/junit.xml
                        ''',
                        returnStatus: true
                    )

                    int resultadoEjecucion = sh(
                    script: '''
                        set -e
                        docker run --rm \
                            -v "${WORKSPACE}/reports:/app/reports" \
                            etl-pytest:${BUILD_NUMBER} \
                            python -c "from lineal import main; main()"
                    ''',
                    returnStatus: true
                    )

                    if (resultadoEjecucion != 0) {
                        error('Falló la ejecución de lineal.main() y no se generaron los reportes.')
                    }

                    if (resultadoGrafica != 0) {
                        error('No se pudo generar la grafica de knn.')
                    }
                }
            }
        }
    }

    post {
        always {
            junit(
                testResults: 'reports/junit.xml', 'coef_optimos.json', 'resultado_prediccion.json'
                allowEmptyResults: true
            )

            archiveArtifacts(
                artifacts: 'reports/**/*',
                allowEmptyArchive: true,
                fingerprint: true
            )
        }
    }
}
