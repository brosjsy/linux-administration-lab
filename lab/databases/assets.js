const assets = db.getSiblingDB('inventory').assets;
assets.createIndex({asset: 1}, {unique: true});
assets.insertMany([
  {asset: 'vm01', os: 'Ubuntu', patches: 3},
  {asset: 'vm02', os: 'Rocky', patches: 1}
]);
assets.updateOne({asset: 'vm01'}, {$set: {patches: 0}});
printjson(assets.find({patches: {$gt: 0}}, {_id: 0}).toArray());
