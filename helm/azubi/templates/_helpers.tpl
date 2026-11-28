{{- define "azubi.labels" -}}
app.kubernetes.io/managed-by: Helm
app.kubernetes.io/part-of: azubi
helm.sh/chart: {{ .Chart.Name }}-{{ .Chart.Version }}
{{- end }}
