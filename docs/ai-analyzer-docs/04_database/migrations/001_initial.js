exports.up = function(knex) {
  return knex.schema
    .createTable('users', table => {
      table.uuid('id').primary().defaultTo(knex.raw('gen_random_uuid()'));
      table.string('email', 255).unique().notNullable();
      table.string('api_key_hash', 255).unique().notNullable();
      table.string('plan', 50).notNullable().defaultTo('free');
      table.timestamp('created_at').defaultTo(knex.fn.now());
    })
    .createTable('analysis_requests', table => {
      table.uuid('id').primary().defaultTo(knex.raw('gen_random_uuid()'));
      table.uuid('user_id').notNullable().references('users.id');
      table.text('url');
      table.text('business_description');
      table.string('status', 50).notNullable().defaultTo('pending');
      table.string('priority', 20).notNullable().defaultTo('standard');
      table.timestamps(true, true);
    });
};

exports.down = function(knex) {
  return knex.schema
    .dropTableIfExists('analysis_requests')
    .dropTableIfExists('users');
};
