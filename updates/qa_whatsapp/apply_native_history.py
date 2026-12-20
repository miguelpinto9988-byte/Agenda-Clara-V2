from pathlib import Path
import sys
base=Path(sys.argv[1]) if len(sys.argv)>1 else Path("AgendaClara")
p=base/"whatsapp-native/main.go"
s=p.read_text()
def sub(s,a,b):
    assert s.count(a)==1,(a,s.count(a))
    return s.replace(a,b,1)
s=sub(s,'if r.Days == 30 || r.Days == 90 || r.Days == 365 {','if r.Days >= 1 && r.Days <= 365 {')
s=sub(s,'''\t\tif e.Data != nil {
\t\t\tt.processHistory(e.Data, "", nil)
\t\t}''','''\t\tif e.Data != nil {
\t\t\tt.mu.Lock()
\t\t\tdays := t.days
\t\t\tt.mu.Unlock()
\t\t\ttexts := map[string]map[string]bool{}
\t\t\tcount := t.processHistory(e.Data, "", nil, days, texts)
\t\t\tt.emit(object{"type":"history_done","jid":"","messages":count,"failed_chunks":0,"has_pointers":true,"period_days":days,"texts_by_group":groupTextCounts(texts)})
\t\t}''')
a=s.index('func (t *transport) deliver('); b=s.index('func (t *transport) processHistory(',a)
delivery=s[a:b]
delivery=delivery.replace('historical bool) {','historical bool) bool {',1)
delivery=delivery.replace('\n\t\treturn\n','\n\t\treturn false\n')
pos=delivery.rindex('\n}')
delivery=delivery[:pos]+'\n\treturn true'+delivery[pos:]
s=s[:a]+delivery+s[b:]
s=sub(s,'''func (t *transport) processHistory(h *waHistorySync.HistorySync, only string, scope map[string]bool) int {''','''func groupTextCounts(texts map[string]map[string]bool) map[string]int {
\tout := map[string]int{}
\tfor jid, ids := range texts { out[jid] = len(ids) }
\treturn out
}

func (t *transport) processHistory(h *waHistorySync.HistorySync, only string, scope map[string]bool, days int, texts map[string]map[string]bool) int {''')
s=sub(s,'''\tcount := 0
\tt.mu.Lock()
\tdays := t.days
\tt.mu.Unlock()
\tcutoff''','''\tcount := 0
\tcutoff''')
s=sub(s,'''\t\tfor _, wm := range msgs {
\t\t\te, err := cli.ParseWebMessage''','''\t\tfor _, wm := range msgs {
\t\t\tif !t.allowed(id) { break } // permission can be revoked while a batch is being scanned
\t\t\te, err := cli.ParseWebMessage''')
s=sub(s,'''\t\t\tt.deliver(e, true)
\t\t\tcount++''','''\t\t\tmessageID := string(e.Info.ID)
\t\t\tif messageID == "" || texts[id][messageID] { continue }
\t\t\tif t.deliver(e, true) {
\t\t\t\tif texts[id] == nil { texts[id] = map[string]bool{} }
\t\t\t\ttexts[id][messageID] = true
\t\t\t\tcount++
\t\t\t}''')
s=sub(s,'''\tns := append([]*waE2E.HistorySyncNotification(nil), t.notifications...)
\tt.mu.Unlock()''','''\tns := append([]*waE2E.HistorySyncNotification(nil), t.notifications...)
\tdays := t.days
\tt.mu.Unlock()
\ttexts := map[string]map[string]bool{}''')
s=s.replace('fmt.Sprintf("%s:%d", id, t.days)','fmt.Sprintf("%s:%d", id, days)')
s=sub(s,'''\t\t\tt.emit(object{"type": "history_done", "jid": only, "messages": 0, "failed_chunks": 0, "has_pointers": true, "already_processed": true})''','''\t\t\tt.emit(object{"type": "history_done", "jid": only, "messages": 0, "failed_chunks": 0, "has_pointers": true, "already_processed": true, "period_days": days, "texts_by_group": groupTextCounts(texts)})''')
s=sub(s,'count += t.processHistory(h, only, needed)','count += t.processHistory(h, only, needed, days, texts)')
s=sub(s,'''t.emit(object{"type": "history_done", "jid": only, "messages": count, "failed_chunks": failed, "has_pointers": len(ns) > 0})''','''t.emit(object{"type": "history_done", "jid": only, "messages": count, "failed_chunks": failed, "has_pointers": len(ns) > 0, "period_days": days, "texts_by_group": groupTextCounts(texts)})''')
p.write_text(s)
t=base/"whatsapp-native/main_test.go"
tests=t.read_text().replace('tr.processHistory(h, "", nil)', 'tr.processHistory(h, "", nil, tr.days, map[string]map[string]bool{})')
# Exercise actual scoped history handling with two selected groups, one disallowed group, and duplicate IDs.
tests=tests.replace('selected: map[string]bool{"123@g.us": true}, enabled: true, days: 90','selected: map[string]bool{"123@g.us": true, "789@g.us":true}, enabled: true, days: 90',1)
a=tests.index('\th := &waHistorySync.HistorySync');b=tests.index('\n\ttr.mu.Lock()',a)
tests=tests[:a]+'''\th := &waHistorySync.HistorySync{Conversations: []*waHistorySync.Conversation{
      conv("456@g.us","private unselected text"), conv("123@g.us","Entregar informe mañana"),
      conv("123@g.us","duplicado"), conv("789@g.us","Leer una guía"),
    }}
    oldStamp:=uint64(time.Now().Add(-48*time.Hour).Unix())
    old:=conv("123@g.us","Fuera del periodo")
    old.Messages[0].Message.MessageTimestamp=&oldStamp
    old.Messages[0].Message.Key.ID=proto.String("old-id")
    h.Conversations=append(h.Conversations, old)
    texts:=map[string]map[string]bool{}
    if got:=tr.processHistory(h,"",nil,1,texts);got!=2 { t.Fatalf("expected two unique authorized messages, got %d",got) }
    counts:=groupTextCounts(texts)
    if counts["123@g.us"]!=1 || counts["789@g.us"]!=1 || counts["456@g.us"]!=0 || len(counts)!=2 {
      t.Fatalf("unexpected counts by authorized group: %v",counts)
    }
    for i:=0;i<2;i++ { select {
      case event:=<-tr.queue:
        if (event["jid"]!="123@g.us" && event["jid"]!="789@g.us") || event["historical"]!=true {
          t.Fatal("unexpected history event")
        }
      default:t.Fatal("selected message missing")
    }}
    if len(tr.queue)!=0 {t.Fatal("unselected, duplicate, or out-of-window message queued")}
    if _, exists := tr.anchors["456@g.us"]; exists {t.Fatal("unselected message anchor retained")}
'''+tests[b:]
t.write_text(tests)
