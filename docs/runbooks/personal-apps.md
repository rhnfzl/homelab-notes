# Check and restore personal apps

I use these apps to track pages, save reading, and maintain a family tree. Their data matters more than their containers. Rehearse each restore with a small fixture before depending on the backup.

## Price watch with changedetection.io

changedetection.io checks selected parts of a product page. The price relay carries the selected change into the notification flow. A page redesign or a consent dialog can look like a price change. I check what the watcher extracted before I trust the alert. [changedetection.io](https://github.com/dgtlmoon/changedetection.io).

The [price watch example](../../examples/price-watch/README.md) runs the fixture locally and shows how a selector keeps a heading change out of the price history.

1. Host an HTML fixture on an isolated test server. Give it a heading and `<span id="price">42.00</span>`.
2. Point a disposable watch at that page and select `#price`. Send notifications to a test receiver.
3. Edit the heading. The price watch should stay quiet. Set the price to `35.00` and check the alert shows that value.
4. Remove the element. Check that the watch or relay reports missing input instead of interpreting it as zero.

Save the watcher settings with its supported backup. Restore them into an instance that can only reach the fixture, then repeat the check. Keep real URLs, watch lists, and alert destinations in private storage.

### Recover price alerts without sending repeats

The watch remembers what the page showed. The relay remembers which offers triggered alerts. A separate delivery record says whether an alert reached the notification provider. Restoring the watch alone can make an old offer look new.

1. Pause polling and delivery. Restore the watch, comparison history and pending alerts from a consistent point.
2. Check the product variant, availability, currency and price against the fixture. Treat a missing offer as unknown.
3. Match each pending alert to a saved receipt using its original event ID. Skip confirmed deliveries.
4. Hold uncertain deliveries for review. A timeout can occur after the provider accepted the message.
5. Replay a confirmed drop twice against a test receiver. Check that the receiver gets no extra copy.
6. Submit a new qualifying drop with a new event ID. Check that the receiver gets one alert before resuming delivery.

The [offline relay exercise](../../examples/price-relay/README.md#replay-a-restored-queue) tests that decision with synthetic events. Keep receipt contents and purchase history private.

## Family tree with Gramps Web

Gramps Web keeps family records and the files attached to them. Rehearse with two fictional relatives, one relationship, and one dummy image. Export the tree as Gramps XML and export its media. Restore both into an isolated instance. Open the relationship and the image after the import. [Gramps Web export documentation](https://github.com/gramps-project/gramps-web-docs/blob/main/docs/en/administration/export.md).

If your recovery plan also covers accounts and server settings, include those in the protected backup and test them separately. A tree export alone covers the tree data. Disable public sharing and outbound notifications on the restore instance. [Gramps Web backup documentation](https://github.com/gramps-project/gramps-web-docs/blob/main/docs/en/administration/backups.md).

The [Gramps Web example](../../examples/gramps-web/README.md) rehearses restoring a fictional tree into a separate container.

## From feed to saved article

RSSHub provides feeds for some of my sources. FreshRSS reads the feeds and can send an article to a Readability service when the feed has only an excerpt. n8n sends marked items to Readeck or Karakeep according to the workflow's selection rules.

1. Serve a fictional feed item with an excerpt and a link to an HTML fixture. Include a paragraph and a relative image link.
2. Refresh the feed. Check that the stored article contains the paragraph and that the image link resolves from the article URL.
3. Mark the item in a disposable setup. Run a copy of the automation and check that the item appears in the intended reading app.
4. Run the automation again with the same item. Check for a duplicate and compare the result with the rule you chose for repeats.

The [feed generation](../../examples/feed-generation/README.md), [FreshRSS](../../examples/freshrss/README.md), and [n8n CLI](../../examples/workflow/README.md) examples test components separately. This combined rehearsal is a guide for your own setup.

## Karakeep and Readeck

I use Karakeep to file links and notes. I use Readeck to save articles and keep links to books and PDFs. A useful restore recovers what I saved along with the labels that help me find it. [Karakeep example](../../examples/karakeep/README.md) and [Readeck example](../../examples/readeck/README.md).

For Karakeep, save a test link and assign a tag. Restore the app data and check that the item and its tag survive. If your deployment uses a separate search service, check its index or rebuild it from the recovered data. For Readeck, save a synthetic article and verify that you can open it after the source page goes away.

### Books and PDFs

For PDF links kept in Readeck, I check the bookmark and the underlying file separately. I tested a direct PDF link. Readeck kept the link without a copy of the document. Use a self-authored document and keep its file in a separate backup.

1. Bookmark a test PDF. Add a title and label that you can search for later.
2. Back up the Readeck data and keep a separate copy of the original PDF.
3. Restore both. Find the bookmark by label and open the independently restored file.

## CouchDB for note sync

I use CouchDB as a sync store for notes. A client may have a note locally when the store has never received it. Rehearse with a disposable database and two empty clients. Write one synthetic note in the first client. Wait for it to appear in the second, then restore the database and check it from another clean client. [Apache CouchDB](https://github.com/apache/couchdb).

Keep the restore away from live clients while you test it. Where the client encrypts note contents, check that you can recover the decryption material separately. Keep sync configuration and personal note files private.

The procedures use synthetic inputs. I have not run these drills on live app data for this guide. See [backups and restores](../backups.md) for the common restore process.
