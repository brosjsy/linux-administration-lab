# MongoDB | Asset inventory and archive recovery

Start `python3 lab/databases/db_lab.py mongo --pause` from the repository root. The [server runner](db_lab.py) starts the official MongoDB 8.0 image with a temporary administrator inside an isolated container. Read [assets.js](assets.js) to see how the first write creates the collection and how a unique index protects asset names.

## Query and inspect

Open the printed mongosh command in a second terminal. Use only this disposable server.

```javascript
const inventory = db.getSiblingDB('inventory')
inventory.assets.find({}, {_id:0}).sort({asset:1})
inventory.assets.getIndexes()
inventory.assets.aggregate([{$group:{_id:"$os",pending:{$sum:"$patches"}}}])
inventory.assets.find({asset:"vm02"}).explain("executionStats")
inventory.assets.insertOne({asset:"vm01", os:"Ubuntu", patches:3})
```

The final insert should fail with duplicate key E11000. This verifies the unique constraint. Expect two documents, zero outstanding patches on vm01 and one on vm02. Exit with `exit`.

## Restore a second namespace by hand

Keep the runner paused. The following helper uses the disposable container's environment. Keep the archive private. Redis and MySQL examples have their own shell helpers.

```bash
read -r -p 'Lab ID: ' cid
umask 077
work=$(mktemp -d)
lab_mongo() {
  docker exec -i "$cid" sh -c 'exec "$@" -u lab -p "$MONGO_INITDB_ROOT_PASSWORD" --authenticationDatabase admin' lab "$@"
}
lab_mongo mongodump --db=inventory --archive > "$work/assets.archive"
test -s "$work/assets.archive" && lab_mongo mongorestore --archive --stopOnError \
  --nsFrom='inventory.*' --nsTo='review.*' < "$work/assets.archive"
lab_mongo mongosh --quiet --eval 'printjson(db.getSiblingDB("review").assets.getIndexes())'
lab_mongo mongosh --quiet --eval 'printjson(db.getSiblingDB("review").assets.find({}, {_id:0}).toArray())'
```

Check the restored documents and unique asset_1 index. Remove the manual copy with `rm -- "$work/assets.archive" && rmdir "$work"`. Press Enter in the original terminal. A separate automated restore checks both databases before cleanup.

**Extension** | Design a reporting identity restricted to read on inventory. Explain how you would take a consistent snapshot while writes continue. This lab uses a quiet standalone instance.

[MongoDB dump](https://www.mongodb.com/docs/database-tools/mongodump/) · [Namespace restore](https://www.mongodb.com/docs/database-tools/mongorestore/)
