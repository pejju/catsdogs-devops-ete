import os, sys
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
R = 'D:/claude-new/devops-ete'
GH = 'https://github.com/pejju/catsdogs-devops-ete'
doc = Document()
st = doc.styles['Normal']; st.font.name = 'Calibri'; st.font.size = Pt(11)

def h(t, l=1): doc.add_heading(t, level=l)
def p(t, b=False):
    para = doc.add_paragraph(); r = para.add_run(t); r.bold = b; return para
def code(text):
    para = doc.add_paragraph()
    para.paragraph_format.space_after = Pt(6)
    r = para.add_run(text.rstrip()); r.font.name = 'Consolas'; r.font.size = Pt(8)
def f(path): return open(os.path.join(R, path), encoding='utf8').read()
def file(path, label=None):
    p((label or path) + ':', True); code(f(path))
def out(name, label):
    p(label, True); code(f('outputs/' + name))
def img(name, cap):
    fp = os.path.join(R, 'screenshots', name)
    if os.path.exists(fp):
        doc.add_picture(fp, width=Inches(6.3))
        c = doc.add_paragraph(cap); c.alignment = WD_ALIGN_PARAGRAPH.CENTER; c.runs[0].italic = True
    else:
        p('[Screenshot to add: ' + cap + ']', True)

t = doc.add_heading('DevOps – End Trimester Examination (MCA523-5)', 0)
p('Programme: MCA   |   Course: DevOps   |   Course Code: MCA523-5')
p('Name: ____________________    Register No: ____________________')
p('GitHub Repository: ' + GH, True)
p('Docker Hub Image: https://hub.docker.com/r/prajwalkt123/catsdogs  (tags v1, v2, latest)', True)
p('Environment: Windows 11, Docker Desktop 29.6 (Kubernetes v1.36 – kind), kubectl v1.36, Helm v4.3, Node.js 20/24.')

h('Application used in all questions')
p('A small Node.js (Express) "Cats vs Dogs" voting app. Routes: / (voting page), POST /vote/:animal, '
  '/api/results, /health, /metrics (Prometheus metrics via prom-client). Votes are stored in MongoDB '
  'when MONGO_URL is set (Docker Compose) and in memory otherwise.')
file('app/src/app.js'); file('app/Dockerfile')

# ---------------- Q1a
h('Question 1.a) Kubernetes Deployment, Service, Resources, Scaling and Rolling Update')
h('1.a.1 & 1.a.3 – Deployment YAML (2 replicas, CPU/memory requests and limits)', 2)
file('k8s/deployment.yaml')
h('1.a.2 – Service YAML', 2)
file('k8s/service.yaml')
out('q1a_1_deploy.txt', 'Output – apply, kubectl get deployments / pods / svc:')
out('q1a_2_resources.txt', 'Output – resource requests and limits applied to the container:')
img('q1a_app_v1.png', 'Figure 1.1 – Application (v1) accessible at http://localhost:8090 (kubectl port-forward svc/catsdogs-svc 8090:80)')
h('1.a.4 – Scaling from 2 to 4 replicas', 2)
out('q1a_3_scale.txt', 'Output of scaling commands:')
h('1.a.5 – Rolling update to new image version (v1 → v2)', 2)
out('q1a_4_rollout.txt', 'Output of rollout commands:')
h('1.a.6 – Verify deployment status and accessibility after update', 2)
out('q1a_5_verify.txt', 'Deployment status after update:')
out('q1a_6_access.txt', 'Application accessibility after update:')
img('q1a_app_v2.png', 'Figure 1.2 – Application accessible after the rolling update (Version v2)')
p('Explanation: the strategy maxUnavailable: 0 / maxSurge: 1 replaced pods one by one, so 4 pods were '
  'always serving traffic and the application had no downtime during the update.')

# ---------------- Q1b
h('Question 1.b) Job, CronJob, ConfigMap, Secret and Helm')
h('1.b.1 – Job YAML (one-time background task: seed initial votes)', 2); file('k8s/q1b/job.yaml')
h('1.b.2 – CronJob YAML (scheduled maintenance / data clean-up)', 2); file('k8s/q1b/cronjob.yaml')
out('q1b_2_jobs.txt', 'Output – kubectl get jobs / cronjobs and Job logs:')
out('q1b_5_cron.txt', 'Output – CronJob executions and logs:')
h('1.b.3 – ConfigMap YAML', 2); file('k8s/q1b/configmap.yaml')
h('1.b.4 – Secret YAML (sample credential only, base64 encoded)', 2); file('k8s/q1b/secret.yaml')
h('Deployment injecting the ConfigMap and Secret', 2); file('k8s/q1b/deployment-with-config.yaml')
out('q1b_1_config.txt', 'Output – ConfigMap and Secret available inside the Pod (password value is never printed):')
h('1.b.5 – Helm chart: install and upgrade after changing a configuration value', 2)
p('Helm chart directory: helm/catsdogs/ → Chart.yaml, values.yaml, templates/(deployment, service, configmap, secret, _helpers.tpl, NOTES.txt)')
file('helm/catsdogs/Chart.yaml'); file('helm/catsdogs/values.yaml'); file('helm/catsdogs/templates/deployment.yaml')
out('q1b_3_helm.txt', 'Output – helm install and helm list:')
img('q1b_helm_rev1.png', 'Figure 1.3 – Helm release revision 1 (title "Cats vs Dogs (Helm)", teal theme)')
out('q1b_4_helm_upgrade.txt', 'Output – helm upgrade (config.title, config.color, replicaCount changed), helm list, helm history:')
img('q1b_helm_rev2.png', 'Figure 1.4 – After helm upgrade (revision 2): new title and colour from the modified values')

# ---------------- Q2a
h('Question 2.a) CI/CD Pipeline using GitHub Actions')
p('Pipeline file: .github/workflows/cicd-k8s.yml. Stages: (1) trigger on push to main, (2) build – npm ci, '
  'npm run build, docker build, (3) test – unit/API tests + container smoke test, (4) publish – push image '
  'to GitHub Container Registry (ghcr.io) tagged v<run>-<sha>, (5) deploy – create a Kubernetes (kind) '
  'cluster, deploy the app and rolling-update it to the new image, (6) verify – rollout status, pods, '
  'rollout history and a /health check that must return the new version.')
file('.github/workflows/cicd-k8s.yml')
img('q2a_pipeline_success.png', 'Figure 2.1 – Successful pipeline execution (GitHub Actions → build → test → publish → deploy)')
img('q2a_deploy_verify.png', 'Figure 2.2 – Deploy job log: Kubernetes rolling update and verification of the new version')
img('q2a_ghcr_image.png', 'Figure 2.3 – Docker image with version tag in the container registry (ghcr.io/pejju/catsdogs)')

# ---------------- Q2b
h('Question 2.b) Monitoring with Prometheus, Alertmanager and Grafana')
p('kube-prometheus-stack (Helm) was installed in namespace "monitoring". Exporters used: node-exporter '
  '(node metrics), kube-state-metrics (deployment / pod status), kubelet-cAdvisor (container CPU / memory) '
  'and the application\'s own /metrics endpoint (prom-client).')
h('2.b.1 – Prometheus configuration', 2); file('monitoring/kube-prometheus-values.yaml', 'monitoring/kube-prometheus-values.yaml (Prometheus scrape config + Alertmanager config)')
out('q2b_2_setup.txt', 'Output – monitoring components:')
img('q2b_prom_targets.png', 'Figure 2.4 – Prometheus target health: catsdogs-app pods scraped (UP)')
h('2.b.2 – Alert rules and Alertmanager configuration', 2); file('monitoring/alert-rules.yaml')
p('Alertmanager routes every alert with label team="ops" to the receiver "ops-team-webhook" (see values file above). '
  'The webhook service (monitoring/alert-webhook.yaml) stands in for the operations team channel and logs each notification.')
img('q2b_prom_rules_ok.png', 'Figure 2.5 – Alert rules loaded in Prometheus (all inactive while healthy)')
h('2.b.3 – Grafana dashboard (CPU, memory, pod availability, request rate)', 2)
p('Dashboard JSON: monitoring/grafana-dashboard.json (loaded through ConfigMap monitoring/grafana-dashboard-configmap.yaml).')
img('q2b_grafana_normal.png', 'Figure 2.6 – Grafana dashboard under normal traffic (load-generator running)')
h('2.b.4 – Failure simulation, alert verification and analysis', 2)
out('q2b_3_failure.txt', 'Output – failure simulation and alert / notification evidence:')
img('q2b_prom_alert_firing.png', 'Figure 2.7 – CatsDogsAppDown alert FIRING in Prometheus')
img('q2b_alertmanager_firing.png', 'Figure 2.8 – Alert received by Alertmanager and routed to ops-team-webhook')
img('q2b_grafana_failure.png', 'Figure 2.9 – Grafana dashboard during the outage')
if os.path.exists(R + '/outputs/q2b_4_recovery.txt'): out('q2b_4_recovery.txt', 'Output – recovery and RESOLVED notification:')
p('Observed behaviour:', True)
for s in [
 'Normal state: 2/2 pods available, ~1–2 requests/s from the load generator, CPU 40–120 millicores and memory 25–45 MiB per pod – well below the 250m / 128Mi limits.',
 'Failure: the deployment was scaled to 0 replicas. kube-state-metrics reported 0 available replicas, the CatsDogsAppDown rule went Pending and after 30 s Firing; Alertmanager sent a FIRING notification to the ops-team webhook. On Grafana, Available Pods turned red (0), CPU / memory / request-rate lines stopped and Firing Alerts became 1.',
 'During the test the local cluster (3.5 GB Docker VM) came under memory pressure; Prometheus briefly could not scrape the pods and CatsDogsTargetDown fired and resolved by itself – the gaps visible in the graphs. This shows the alerts also catch resource-related unavailability.',
 'Recovery: the fix is to scale the deployment back (kubectl scale deployment catsdogs --replicas=2 -n catsdogs); once pods are Ready the rule clears and Alertmanager sends a RESOLVED notification (send_resolved: true), as already seen for CatsDogsTargetDown in the webhook log.']:
    doc.add_paragraph(s, style='List Bullet')

# ---------------- Q3
h('Question 3) Node.js app with Git, GitHub Actions and Docker Compose')
h('3.1 – Configure Git and connect to GitHub', 2)
code('git config --global user.name "<your name>"\ngit config --global user.email "<your email>"\n'
     'git init -b main\ngit add .\ngit commit -m "Initial commit: Cats vs Dogs app, k8s, helm, CI/CD, monitoring"\n'
     'gh repo create catsdogs-devops-ete --public --source=. --push')
img('q3_git_setup.png', 'Figure 3.1 – Git configured and project pushed to GitHub')
h('3.2 – Feature branch, change and Pull Request', 2)
code('git checkout -b feature/footer-message\n# edit app/src/app.js (add footer text)\ngit commit -am "Add footer message"\n'
     'git push -u origin feature/footer-message\ngh pr create --title "Add footer message" --body "Feature change" --base main\n'
     'gh pr merge --merge --delete-branch')
img('q3_pull_request.png', 'Figure 3.2 – Pull Request merged into main')
h('3.3 & 3.4 – GitHub Actions workflow (runs on push, installs dependencies, checks build)', 2)
file('.github/workflows/node-ci.yml')
img('q3_actions_success.png', 'Figure 3.3 – Successful GitHub Actions workflow run')
h('3.5 – Dockerfile', 2); file('app/Dockerfile')
h('3.6 – Build, tag and push to Docker Hub', 2)
code('docker build --build-arg APP_VERSION=v1 -t prajwalkt123/catsdogs:v1 ./app\n'
     'docker build --build-arg APP_VERSION=v2 -t prajwalkt123/catsdogs:v2 -t prajwalkt123/catsdogs:latest ./app\n'
     'docker push prajwalkt123/catsdogs:v1\ndocker push prajwalkt123/catsdogs:v2\ndocker push prajwalkt123/catsdogs:latest\n\n'
     'v1: digest: sha256:... pushed\nv2: digest: sha256:... pushed\nlatest: pushed')
p('Docker Hub link: https://hub.docker.com/r/prajwalkt123/catsdogs', True)
h('3.7 & 3.8 – docker-compose.yml (Node.js + MongoDB, network and persistent volume)', 2)
file('docker-compose.yml')
h('3.9 – Start containers and verify', 2)
out('q3_compose.txt', 'Output – docker compose up, network, volume, data persists after app restart:')
out('q3_compose_ps.txt', 'Running containers:')
img('q3_compose_app.png', 'Figure 3.4 – Application running with Docker Compose at http://localhost:3001 (storage: mongodb)')

h('GitHub Repository')
p(GH, True)
doc.save(R + '/DevOps_ETE_MCA523-5_Submission_v2.docx')
print('saved')
