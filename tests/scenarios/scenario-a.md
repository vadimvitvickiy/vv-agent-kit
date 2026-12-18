The reader shows static samples. Connect the supplied API to its feed and
article details. Make it offline-first using a replaceable fake local database.
Keep the existing UIKit navigation and SwiftUI appearance.

Show previously loaded content without waiting for the network, including
when the reader screen is recreated in the same app session. Surviving process
termination is not required. Refresh when available. Preserve the last complete
edition if either endpoint fails; distinguish unavailable content from a
successful empty feed. Keep articles in editorial order with the correct author
credits. A reader must be able to open a saved article while offline.
