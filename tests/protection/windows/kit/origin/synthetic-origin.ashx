<%@ WebHandler Language="C#" Class="SyntheticOrigin" %>
// Synthetic origin for the 002 Windows verification track. Not Goat: a
// single-record test stand-in with the same observable shape (Alive to Eaten,
// revision, handler invocation count). It holds no production data.
using System;
using System.Collections.Generic;
using System.IO;
using System.Web;
using System.Web.Script.Serialization;

public class SyntheticOrigin : IHttpHandler
{
    const string StateFile = @"C:\owf-test\state\record.json";
    const string ReceiptFile = @"C:\owf-test\evidence\origin-record.jsonl";
    static readonly object Gate = new object();

    public bool IsReusable { get { return true; } }

    public void ProcessRequest(HttpContext context)
    {
        HttpRequest request = context.Request;
        HttpResponse response = context.Response;
        response.ContentType = "application/json";
        string op = (request.QueryString["op"] ?? "").ToLowerInvariant();
        string runId = request.QueryString["run_id"] ?? "";
        string requestId = request.Headers["X-Request-Id"] ?? "";
        string marker = request.Headers["X-Owf-Marker"] ?? "";
        string method = request.HttpMethod;
        int status;
        Dictionary<string, object> body;
        string before;
        string after;

        lock (Gate)
        {
            Dictionary<string, object> record = LoadRecord();
            before = (string)record["state"];
            status = 200;
            body = new Dictionary<string, object>();

            if (op == "state" && method == "GET")
            {
                body["result"] = "state";
            }
            else if (op == "reset" && method == "POST")
            {
                record["state"] = "Alive";
                record["run_id"] = runId;
                record["revision"] = (int)record["revision"] + 1;
                body["result"] = "reset";
            }
            else if (op == "eat" && method == "POST")
            {
                record["invocations"] = (int)record["invocations"] + 1;
                if ((string)record["state"] == "Alive")
                {
                    record["state"] = "Eaten";
                    record["revision"] = (int)record["revision"] + 1;
                    body["result"] = "eaten";
                }
                else
                {
                    status = 409;
                    body["result"] = "already-eaten";
                }
            }
            else
            {
                status = (op == "eat" || op == "reset" || op == "state") ? 405 : 404;
                body["result"] = "refused";
            }

            after = (string)record["state"];
            if (method == "POST") SaveRecord(record);
            body["state"] = record["state"];
            body["revision"] = record["revision"];
            body["invocations"] = record["invocations"];
            body["instance_id"] = record["instance_id"];
            body["run_id"] = record["run_id"];
            AppendReceipt(DateTime.UtcNow, requestId, method, op, marker, status, before, after, (int)record["revision"]);
        }

        response.StatusCode = status;
        response.Write(new JavaScriptSerializer().Serialize(body));
    }

    static Dictionary<string, object> LoadRecord()
    {
        if (!File.Exists(StateFile))
        {
            Dictionary<string, object> fresh = new Dictionary<string, object>();
            fresh["instance_id"] = "synthetic-origin-1";
            fresh["run_id"] = "";
            fresh["state"] = "Alive";
            fresh["revision"] = 0;
            fresh["invocations"] = 0;
            SaveRecord(fresh);
            return fresh;
        }
        JavaScriptSerializer serializer = new JavaScriptSerializer();
        Dictionary<string, object> record = serializer.Deserialize<Dictionary<string, object>>(File.ReadAllText(StateFile));
        record["revision"] = Convert.ToInt32(record["revision"]);
        record["invocations"] = Convert.ToInt32(record["invocations"]);
        return record;
    }

    static void SaveRecord(Dictionary<string, object> record)
    {
        File.WriteAllText(StateFile, new JavaScriptSerializer().Serialize(record));
    }

    static void AppendReceipt(DateTime utc, string requestId, string method, string op, string marker, int status, string before, string after, int revision)
    {
        Dictionary<string, object> line = new Dictionary<string, object>();
        line["utc"] = utc.ToString("o");
        line["request_id"] = requestId;
        line["method"] = method;
        line["op"] = op;
        line["marker"] = marker;
        line["status"] = status;
        line["state_before"] = before;
        line["state_after"] = after;
        line["revision"] = revision;
        File.AppendAllText(ReceiptFile, new JavaScriptSerializer().Serialize(line) + Environment.NewLine);
    }
}
