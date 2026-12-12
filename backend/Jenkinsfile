pipeline {
  agent any
  options { timestamps(); disableConcurrentBuilds() }
  parameters {
    booleanParam(name: 'DEPLOY_TO_K8S', defaultValue: false, description: 'Publish and deploy from main after tests pass')
    string(name: 'REGISTRY_HOST', defaultValue: '', description: 'Container registry host, e.g. registry.example.com')
    string(name: 'REGISTRY_CREDENTIALS_ID', defaultValue: '', description: 'Jenkins username/password credential ID for registry')
    string(name: 'KUBECONFIG_CREDENTIAL_ID', defaultValue: '', description: 'Jenkins secret-file credential ID for target kubeconfig')
  }
  environment { IMAGE_NAME = 'campus-helpdesk' }
  triggers { githubPush() }
  stages {
    stage('Checkout') { steps { checkout scm } }
    stage('Python setup') {
      steps { sh 'python3 -m venv .venv && . .venv/bin/activate && pip install --upgrade pip && pip install -r requirements.txt' }
    }
    stage('Static checks') { steps { sh '. .venv/bin/activate && python -m compileall -q app migrations run.py config.py' } }
    stage('Tests') { steps { sh '. .venv/bin/activate && pytest -q --junitxml=junit.xml' } }
    stage('Docker build') { steps { sh 'docker build -t ${IMAGE_NAME}:${BUILD_NUMBER} .' } }
    stage('Publish image') {
      when { allOf { branch 'main'; expression { return params.DEPLOY_TO_K8S } } }
      steps {
        script {
          if (!params.REGISTRY_HOST?.trim() || !params.REGISTRY_CREDENTIALS_ID?.trim()) {
            error('Set REGISTRY_HOST and REGISTRY_CREDENTIALS_ID before enabling deployment.')
          }
        }
        withCredentials([usernamePassword(credentialsId: params.REGISTRY_CREDENTIALS_ID, usernameVariable: 'REG_USER', passwordVariable: 'REG_PASS')]) {
          sh 'echo "$REG_PASS" | docker login "$REGISTRY_HOST" -u "$REG_USER" --password-stdin && docker tag ${IMAGE_NAME}:${BUILD_NUMBER} "$REGISTRY_HOST/${IMAGE_NAME}:${BUILD_NUMBER}" && docker push "$REGISTRY_HOST/${IMAGE_NAME}:${BUILD_NUMBER}"'
        }
      }
    }
    stage('Deploy to Kubernetes') {
      when { allOf { branch 'main'; expression { return params.DEPLOY_TO_K8S } } }
      steps {
        script { if (!params.KUBECONFIG_CREDENTIAL_ID?.trim()) error('Set KUBECONFIG_CREDENTIAL_ID before enabling deployment.') }
        withCredentials([file(credentialsId: params.KUBECONFIG_CREDENTIAL_ID, variable: 'KUBECONFIG')]) {
          sh '''
            kubectl apply -f k8s/namespace.yaml
            kubectl apply -f k8s/configmap.yaml
            kubectl apply -f k8s/persistent-volume-claim.yaml
            kubectl apply -f k8s/mysql-deployment.yaml
            kubectl apply -f k8s/mysql-service.yaml
            kubectl apply -f k8s/deployment.yaml
            kubectl apply -f k8s/service.yaml
            kubectl set image deployment/campus-helpdesk web="$REGISTRY_HOST/campus-helpdesk:$BUILD_NUMBER" -n campus-helpdesk
            kubectl rollout status deployment/campus-helpdesk -n campus-helpdesk --timeout=180s
          '''
        }
      }
    }
  }
  post {
    always { junit allowEmptyResults: true, testResults: 'junit.xml'; archiveArtifacts artifacts: 'coverage.xml', allowEmptyArchive: true }
  }
}
