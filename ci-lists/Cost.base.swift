import LoomCompiler
import XCTest
@testable import LoomCore

final class ListCostTests: XCTestCase {
    func testOneChangedRow() throws {
        for packed in [true, false] { for planned in [true, false] {
            let count = 10_000
            func row(_ key: Int, _ revision: Int) -> Value { packed ? LoomTableRow.compact(height: 40, key: key + 1, revision: revision) : LoomTableRow.row(height: 40, key: key + 1, revision: revision) }
            let session = LoomLayoutSession(document: try LoomCompiler.compile("state rows = []\nScrollView { List(spacing: 0) { for row in rows key row.k ?? row % 4294967296 { Rect().frame(height: 40) } } }"), measurer: FixedMeasurer(), visibleRowsOnly: true)
            let page = session.runtime
            var rows = (0 ..< count).map { row($0, 0) }
            let order = Array(1 ... count)
            page.set("rows", .list(rows))
            var times: [Double] = []
            for step in 1 ... 120 {
                let at = (step * 7919) % count, value = LoomTableRow.row(height: 40, key: at + 1, revision: step), newest = count - 1 - at
                let plan = planned ? LoomListChange(from: count, to: count, prefixLimit: 0, invalidated: [newest], sameKey: { $0 == $1 }, unchanged: { _, _ in true }) : nil
                XCTAssertEqual(plan != nil, planned)
                let old = rows
                rows = old.map { $0 }
                let start = DispatchTime.now().uptimeNanoseconds
                let batch = LoomReversedTableBatch(count: count, order: order, rows: rows, change: plan) { (order[count - 1 - $0], $0 == newest ? value : rows[count - 1 - $0]) }
                let operations = page.listCount(of: "rows") == batch.previousCount ? batch.operations : nil
                let replacement = batch.completeRows ?? (operations == nil ? batch.replacement(for: rows) : nil)
                rows = []
                rows = page.publishList("rows", updates: operations, count: count) { replacement! }.rows
                times.append(Double(DispatchTime.now().uptimeNanoseconds - start) / 1000)
                XCTAssertEqual(rows[at], value)
                XCTAssertEqual(page.value(of: "rows")?.asList, rows)
            }
            times.sort()
            print("COST base \(packed ? "packed" : "record") \(planned ? "with a plan" : "without a plan"): \(String(format: "%.1f us (p10 %.1f, p90 %.1f)", times[60], times[12], times[108]))")
        } }
    }
}
