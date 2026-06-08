'use strict';
/**
 * frida hook 脚本：注入目标进程，拦截指定类的所有方法调用。
 * Python 端通过 script.on('message', ...) 接收事件。
 *
 * 消息格式（JSON）：
 *   { type: 'call',   tid, depth, cls, method, args?, ts }
 *   { type: 'ret',    tid, depth, cls, method, retval?, ts }
 *   { type: 'error',  message }
 *   { type: 'ready',  hookedCount }
 */

var config = {};  // 由 Python 端通过 script.exports.init(cfg) 注入

function matchesPattern(className, patterns) {
    for (var i = 0; i < patterns.length; i++) {
        var p = patterns[i];
        if (p.endsWith('.*')) {
            var prefix = p.slice(0, -2);
            if (className.startsWith(prefix)) return true;
        } else {
            if (className === p) return true;
        }
    }
    return false;
}

function isExcludedMethod(methodName, excludes) {
    for (var i = 0; i < excludes.length; i++) {
        if (methodName.startsWith(excludes[i])) return true;
    }
    return false;
}

// 每线程调用深度计数器
var depthMap = {};

function getDepth(tid) {
    return depthMap[tid] || 0;
}

function incDepth(tid) {
    depthMap[tid] = (depthMap[tid] || 0) + 1;
}

function decDepth(tid) {
    depthMap[tid] = Math.max(0, (depthMap[tid] || 0) - 1);
}

function safeArgStr(arg) {
    try {
        if (arg === null || arg === undefined) return 'null';
        var s = arg.toString();
        return s.length > 80 ? s.slice(0, 80) + '...' : s;
    } catch (e) {
        return '<err>';
    }
}

function hookClass(cls, className) {
    var hookedCount = 0;
    var methods = cls.class.getDeclaredMethods();
    methods.forEach(function (method) {
        var methodName = method.getName();
        if (isExcludedMethod(methodName, config.method_excludes)) return;

        var overloads;
        try {
            overloads = cls[methodName].overloads;
        } catch (e) {
            return;
        }
        if (!overloads) return;

        overloads.forEach(function (overload) {
            try {
                overload.implementation = function () {
                    var tid = Process.getCurrentThreadId();
                    var depth = getDepth(tid);
                    if (depth >= config.max_depth) {
                        return overload.apply(this, arguments);
                    }
                    incDepth(tid);

                    var msg = {
                        type: 'call',
                        tid: tid,
                        depth: depth,
                        cls: className,
                        method: methodName,
                        ts: Date.now()
                    };
                    if (config.capture_args && arguments.length > 0) {
                        var argArr = [];
                        for (var i = 0; i < arguments.length; i++) {
                            argArr.push(safeArgStr(arguments[i]));
                        }
                        msg.args = argArr;
                    }
                    send(msg);

                    var retval;
                    try {
                        retval = overload.apply(this, arguments);
                    } finally {
                        decDepth(tid);
                        var retMsg = {
                            type: 'ret',
                            tid: tid,
                            depth: depth,
                            cls: className,
                            method: methodName,
                            ts: Date.now()
                        };
                        if (config.capture_retval && retval !== undefined) {
                            retMsg.retval = safeArgStr(retval);
                        }
                        send(retMsg);
                    }
                    return retval;
                };
                hookedCount++;
            } catch (e) {
                // 部分方法无法 hook（native、final 桥接等），静默跳过
            }
        });
    });
    return hookedCount;
}

rpc.exports = {
    init: function (cfg) {
        config = cfg;
        var totalHooked = 0;

        Java.perform(function () {
            try {
                Java.enumerateLoadedClasses({
                    onMatch: function (className) {
                        if (!matchesPattern(className, config.class_patterns)) return;
                        try {
                            var cls = Java.use(className);
                            totalHooked += hookClass(cls, className);
                        } catch (e) {
                            send({ type: 'error', message: 'hook ' + className + ': ' + e.message });
                        }
                    },
                    onComplete: function () {
                        send({ type: 'ready', hookedCount: totalHooked });
                    }
                });
            } catch (e) {
                send({ type: 'error', message: 'enumerateLoadedClasses: ' + e.message });
            }
        });
    }
};
