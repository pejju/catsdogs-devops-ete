{{- define "catsdogs.fullname" -}}
{{ .Release.Name }}-catsdogs
{{- end -}}

{{- define "catsdogs.labels" -}}
app: {{ include "catsdogs.fullname" . }}
release: {{ .Release.Name }}
chart: {{ .Chart.Name }}-{{ .Chart.Version }}
{{- end -}}
